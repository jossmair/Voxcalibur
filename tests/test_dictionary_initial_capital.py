"""Regression: dictionary replacement must not lose the initial capital."""
import pytest

from app.core.text_options import TextPostprocessor
from app.core.settings import Settings
from app.core.controller import Controller
from app.core.device_detector import Hardware
from app.core.text import TextLedger

@pytest.mark.parametrize("raw,expected", [
    ("aurevoir demain", "Au revoir demain"),
    ("Aurevoir demain", "Au revoir demain"),
    ("je dis aurevoir", "je dis au revoir"),
    ("  aurevoir demain", "  Au revoir demain"),
    ("« aurevoir demain »", "« Au revoir demain »"),
    ("3 aurevoir", "3 au revoir"),
    ("https://example.fr aurevoir", "https://example.fr au revoir"),
])
@pytest.mark.parametrize("abbreviate", [False, True])
def test_initial_dictionary_replacement(raw, expected, abbreviate):
    processor = TextPostprocessor(
        [{"name": "au revoir", "aliases": ["aurevoir"]}],
        number_style="original", abbreviate_units=abbreviate,
        short_dictation_unpunctuated=False,
    )
    assert processor.apply(raw) == expected

@pytest.mark.parametrize("abbreviate", [False, True])
def test_initial_phrase_alias_before_unit_abbreviation(abbreviate):
    processor = TextPostprocessor(
        [{"name": "pièce jointe", "aliases": ["piese jointe", "6 juin", "250 grammes"]}],
        number_style="digits", abbreviate_units=abbreviate,
        short_dictation_unpunctuated=False,
    )
    assert processor.apply("piese jointe au dossier") == "Pièce jointe au dossier"
    assert processor.apply("6 juin au dossier") == "Pièce jointe au dossier"
    assert processor.apply("250 grammes au dossier") == "Pièce jointe au dossier"
    assert processor.apply("voir piese jointe") == "voir pièce jointe"

def test_capital_preserves_internal_case_and_uncorrected_text():
    processor = TextPostprocessor(
        [{"name": "écoTest", "aliases": ["éko test"]}, {"name": "Voxcalibur", "aliases": ["vox calibre"]}],
        number_style="original", abbreviate_units=False
    )
    assert processor.apply("éko test") == "ÉcoTest"
    assert processor.apply("vox calibre") == "Voxcalibur"
    assert processor.apply("un texte non corrigé") == "un texte non corrigé"

def test_final_text_sent_to_injector_is_capitalized():
    from types import SimpleNamespace
    controller = Controller(
        Settings(vocabulary=[{"name":"bonjour", "aliases":["bon jour"]}]),
        Hardware("fixture", 4, 16 * 2**30, 8 * 2**30),
    )
    controller.ledger = TextLedger()
    controller.ledger.confirm("one", "bon jour tout le monde")
    controller._finalize_text()
    written = []
    controller.injector = SimpleNamespace(insert=lambda value: written.append(value) or True)
    controller._insert_pending(force=True)
    assert written == ["Bonjour tout le monde"]
