"""Local, explicit vocabulary corrections and French number formatting."""

import re
import unicodedata
from decimal import Decimal, InvalidOperation

from num2words import num2words
from text_to_num import alpha2digit
from app.core.units import abbreviate


VOCABULARY_CATEGORIES = (
    ("proper_name", "Noms propres"),
    ("city", "Villes"),
    ("product", "Produits"),
    ("technical", "Mots techniques"),
)
CATEGORY_LABELS = dict(VOCABULARY_CATEGORIES)


_FOLD_TRANSLATION = str.maketrans({"œ": "oe", "Œ": "OE", "’": "'", **dict.fromkeys("-‐‑–—", " ")})


def folded(text):
    chars, starts, ends = [], [], []
    for index, char in enumerate(text):
        if unicodedata.combining(char):
            if ends:
                ends[-1] = index + 1
            continue
        char = char.translate(_FOLD_TRANSLATION)
        for value in unicodedata.normalize("NFKD", char).casefold():
            if unicodedata.combining(value):
                continue
            chars.append(" " if value.isspace() else value)
            starts.append(index)
            ends.append(index + 1)
    return "".join(chars), starts, ends


def key(text):
    # Vocabulary lookup needs no offsets. Only dictation requires the mapping in folded().
    value = unicodedata.normalize("NFKD", text.translate(_FOLD_TRANSLATION)).casefold()
    if not value.isascii():
        value = "".join(c for c in value if not unicodedata.combining(c))
    return " ".join(value.split())


VARIANT_MODES = ("spacing", "double", "sounds", "numbers")


def normalize_vocabulary(entries):
    result = []
    grouped = {}
    for entry in entries if isinstance(entries, list) else []:
        if isinstance(entry, str):
            entry = {"name": entry, "aliases": []}
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            continue
        name = entry["name"].strip()
        if not name or not key(name):
            continue
        aliases = entry.get("aliases", [])
        if not isinstance(aliases, list):
            aliases = []
        normalized = {
            "name": name,
            "aliases": list(
                dict.fromkeys(alias.strip() for alias in aliases if isinstance(alias, str) and alias.strip())
            ),
        }
        category = entry.get("category")
        if isinstance(category, str) and category in CATEGORY_LABELS:
            normalized["category"] = category
        modes = entry.get("variants", [])
        if isinstance(modes, list):
            enabled = [m for m in VARIANT_MODES if m in modes]
            if enabled:
                normalized["variants"] = enabled
        excluded = entry.get("excluded", [])
        if isinstance(excluded, list):
            blocked = sorted({key(text) for text in excluded if isinstance(text, str) and key(text)})
            if blocked:
                normalized["excluded"] = blocked
        identity = unicodedata.normalize("NFC", name).casefold()
        if identity in grouped:
            previous = grouped[identity]
            for field in ("aliases", "variants", "excluded"):
                if field in normalized:
                    values = list(dict.fromkeys(previous.get(field, []) + normalized[field]))
                    if field == "variants":
                        values = [mode for mode in VARIANT_MODES if mode in values]
                    elif field == "excluded":
                        values.sort()
                    previous[field] = values
            if "category" in normalized:
                previous.setdefault("category", normalized["category"])
            continue
        grouped[identity] = normalized
        result.append(normalized)
    return result


def number_variants(word):
    """Only expand French numbers within a phrase, never an isolated quantity."""
    if " " not in word:
        return
    if re.fullmatch(r"[a-z ]+", word):
        converted = alpha2digit(word, "fr", threshold=0)
        if re.search("[a-z]", converted) and re.search("[0-9]", converted):
            yield key(converted)
    for match in re.finditer(r"(?<!\S)(?:0|[1-9][0-9]{0,3})(?!\S)", word):
        if re.search("[a-z]", word):
            yield key(word[: match.start()] + num2words(int(match[0]), lang="fr") + word[match.end() :])


def spelling_variants(word, modes):
    if "double" in modes:
        for match in re.finditer(r"(?<=[a-z])([bcdfglmnprstz])\1?(?=[a-z])", word):
            i, j = match.span()
            yield word[:i] + match[1] * (3 - (j - i)) + word[j:]
    if "sounds" in modes:
        for match in re.finditer(r"\b[cs](?=[eiy])", word):
            yield word[: match.start()] + ("s" if match[0] == "c" else "c") + word[match.end() :]
        for left, right in (
            ("ph", "f"),
            ("eau", "o"),
            ("au", "o"),
            ("ai", "e"),
            ("an", "en"),
            ("in", "ain"),
            ("qu", "k"),
            ("c", "k"),
        ):
            for source, target in ((left, right), (right, left)):
                for match in re.finditer(source, word):
                    i, j = match.span()
                    if "c" in (source, target) and word[j : j + 1] in ("e", "i", "y"):
                        continue
                    yield word[:i] + target + word[j:]


def automatic_variants(entry):
    """Bounded generation, independent of exclusions so the UI can re-enable a form."""
    modes = entry.get("variants", ())
    if not modes:
        return set()
    originals = {key(v) for v in [entry["name"], *entry.get("aliases", [])]}
    generated = set()
    for word in originals:
        if len(word) > 64:
            continue
        if "numbers" in modes:
            generated.update(number_variants(word))
        if not re.fullmatch("[a-z ']+", word):
            continue
        joined = word.replace(" ", "").replace("'", "")
        if len(joined) < 5:
            continue
        alternatives = set(spelling_variants(word, modes))
        generated.update(alternatives)
        if "spacing" in modes:
            generated.add(joined)
            # Pair a single spelling change with a likely syllable break. Keep
            # arbitrary splits for the explicit spellings only.
            for i in range(2, len(joined) - 1):
                generated.add(joined[:i] + " " + joined[i:])
            for variant in alternatives:
                if " " in variant or "'" in variant:
                    continue
                for i in range(2, len(variant) - 1):
                    if variant[i] == variant[i - 1] or (
                        variant[i - 1] in "aeiouy" and variant[i] not in "aeiouy"
                    ):
                        generated.add(variant[:i] + " " + variant[i:])
    return generated - originals


class TermIndex:
    """Longest whole-term match, indexed by first token even for very large lexicons."""

    def __init__(self, terms):
        self.terms = terms
        lengths = {}
        for term in terms:
            if term:
                first = re.match(r"\w+|.", term)[0]
                lengths.setdefault(first, set()).add(len(term))
        self.lengths = {first: sorted(values, reverse=True) for first, values in lengths.items()}

    def matches(self, text):
        # Fold consecutive hyphens/spaces once while retaining original offsets.
        normalized, starts, ends = folded(text)
        if "  " in normalized:
            indices = [i for i, c in enumerate(normalized) if c != " " or not i or normalized[i - 1] != " "]
            normalized = "".join(normalized[i] for i in indices)
            starts = [starts[i] for i in indices]
            ends = [ends[i] for i in indices]
        consumed = 0
        for match in re.finditer(r"(?<!\w)(?:\w+|[^\s\w])", normalized):
            start = match.start()
            if start < consumed:
                continue
            first = match[0]
            for length in self.lengths.get(first, ()):
                end = start + length
                if end > len(normalized):
                    continue
                if end < len(normalized) and (normalized[end].isalnum() or normalized[end] == "_"):
                    continue
                term = normalized[start:end]
                if term in self.terms:
                    yield starts[start], ends[end - 1], term
                    consumed = end
                    break


class Vocabulary:
    def __init__(self, entries):
        self.entries = normalize_vocabulary(entries)
        candidates = {}
        for entry in self.entries:
            for term in [entry["name"], *entry["aliases"]]:
                if normalized := key(term):
                    candidates.setdefault(normalized, set()).add(entry["name"])
        explicit = self.explicit = set(candidates)
        for entry in self.entries:
            if "variants" not in entry:
                continue
            for variant in automatic_variants(entry) - explicit - set(entry.get("excluded", ())):
                candidates.setdefault(variant, set()).add(entry["name"])
        self.generated_conflicts = {k for k, v in candidates.items() if len(v) > 1 and k not in explicit}
        for term in self.generated_conflicts:
            del candidates[term]
        self.conflicts = {term: sorted(names) for term, names in candidates.items() if len(names) > 1}
        self.ambiguous = set(self.conflicts)
        self.replacements = {
            term: next(iter(names)) for term, names in candidates.items() if len(names) == 1 and term
        }
        self.pattern = TermIndex(self.replacements)
        names = {key(entry["name"]) for entry in self.entries}
        self.names_pattern = TermIndex(names)
        # Match complete personal phrases before optional unit abbreviation.
        # A standalone « métré » must not shadow the unit in « un mètre ».
        self.phrase_pattern = TermIndex(
            {term for term in self.explicit if " " in term and term in self.replacements}
        )

    @staticmethod
    def replace_matches(text, pattern, replacement, *, capitalize_initial=False):
        if not pattern.terms:
            return text
        output, position = [], 0
        for start, end, term in pattern.matches(text):
            # A correction at the beginning of a dictation is a sentence
            # start, even if the recognizer supplied a lowercase alias or a
            # number. Opening punctuation is not a preceding word.
            initial = capitalize_initial and position == 0 and all(
                char.isspace() or char in "«“‘\"'([{—–-" for char in text[:start]
            )
            output.extend((text[position:start], replacement(text[start:end], term, initial)))
            position = end
        output.append(text[position:])
        return "".join(output)

    def replacement(self, original, term, initial=False):
        canonical = self.replacements[term]
        # Capitalize only the first letter; preserve all remaining spelling.
        if initial and canonical[0].isalpha():
            return canonical[0].upper() + canonical[1:]
        # Keep the initial capital supplied by the recognizer for lowercase terms.
        if canonical.islower() and original[:1].isupper():
            return canonical[0].upper() + canonical[1:]
        return canonical

    def correct(self, text, *, capitalize_initial=False):
        return self.replace_matches(text, self.pattern, self.replacement, capitalize_initial=capitalize_initial)

    def protect(self, text, saved=None, phrases=False, *, capitalize_initial=False):
        if saved is None:
            saved = {}

        def mask(original, term, initial):
            token = "\ue000" + chr(0xF0000 + len(saved)) + "\ue001"
            saved[token] = self.replacement(original, term, initial) if phrases else original
            return token

        pattern = self.phrase_pattern if phrases else self.names_pattern
        return self.replace_matches(text, pattern, mask, capitalize_initial=capitalize_initial), saved


NUMERIC = re.compile(r"(?<!\w)[+-]?\d+(?:(?:[ \u00a0\u202f]+\d+)|(?:[.,:/-]\d+))*(?!\w)")
URL = re.compile(
    r"\b(?:https?://|www\.)[^\s<>]+|\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|\b[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}(?:/[^\s<>]*)?"
)
MASK = re.compile(r"[\ue000\ue010][\U000f0000-\U000ffffd][\ue001\ue011]")


def protect_urls(text):
    saved = {}

    def mask(match):
        original = match.group().rstrip(".,;:!?…")
        suffix = match.group()[len(original) :]
        token = "\ue010" + chr(0xF0000 + len(saved)) + "\ue011"
        saved[token] = original
        return token + suffix

    return URL.sub(mask, text), saved


def restore(text, saved):
    return MASK.sub(lambda match: saved.get(match.group(), match.group()), text)


def short_dictation(text, protected=None):
    masked, saved = protect_urls(text)
    countable = restore(masked, protected) if protected else masked
    countable, urls = protect_urls(countable)
    words = re.findall(r"\d+(?:[.,:]\d+)*|[^\W\d_]+(?:['’‐‑-][^\W\d_]+)*", countable)
    if len(words) + len(saved) + len(urls) >= 5:
        return text
    chars = []
    for index, char in enumerate(masked):
        previous = masked[index - 1] if index else ""
        following = masked[index + 1] if index + 1 < len(masked) else ""
        numeric = char in ".,:" and previous.isdigit() and following.isdigit()
        chars.append(" " if char in ".,;:!?…" and not numeric else char)
    return restore(re.sub(r"[ \t]+", " ", "".join(chars)).strip(), saved)


def number_in_words(match):
    original = match.group()
    unsigned = original.lstrip("+-")
    if ":" in unsigned or "/" in unsigned or "-" in unsigned:
        return original
    if unsigned.count(".") + unsigned.count(",") > 1:
        return original  # dates, versions and ambiguous numeric sequences
    whole = re.split(r"[.,]", unsigned)[0]
    if any(char.isspace() for char in whole) and not re.fullmatch(r"\d{1,3}(?:[ \u00a0\u202f]\d{3})+", whole):
        return original
    compact = re.sub(r"\s", "", original).replace(",", ".")
    integer = compact.lstrip("+-").split(".")[0]
    if len(integer) > 1 and integer.startswith("0"):
        return original  # preserve leading-zero identifiers and telephone numbers
    try:
        return num2words(Decimal(compact), lang="fr")
    except (ValueError, InvalidOperation, OverflowError, TypeError):
        return original


class TextPostprocessor:
    def __init__(
        self, entries=(), number_style="digits", abbreviate_units=True, short_dictation_unpunctuated=True
    ):
        self.vocabulary = Vocabulary(entries)
        self.number_style = number_style
        self.abbreviate_units = abbreviate_units
        self.short_dictation_unpunctuated = short_dictation_unpunctuated

    @classmethod
    def from_settings(cls, settings, entries=None):
        return cls(
            settings.vocabulary if entries is None else entries,
            settings.number_style,
            settings.abbreviate_units,
            settings.short_dictation_unpunctuated,
        )

    def apply(self, text, language="fr-FR"):
        french = language == "fr-FR"
        text, opaque = protect_urls(text)
        saved = {}
        if french and self.abbreviate_units:
            text, saved = self.vocabulary.protect(text, saved, phrases=True, capitalize_initial=True)
            text = abbreviate(text, self.number_style)
        text = self.vocabulary.correct(text, capitalize_initial=True)
        text, saved = self.vocabulary.protect(text, saved)
        if french and self.number_style == "words":
            text = NUMERIC.sub(number_in_words, text)
        elif french and self.number_style == "digits":
            text = alpha2digit(text, "fr", threshold=2)
        if self.short_dictation_unpunctuated:
            text = short_dictation(text, {**saved, **opaque})
        return restore(restore(text, saved), opaque)
