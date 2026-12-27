from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget

from app.core.controller import Controller
from app.core.settings import Settings
from app.core.text import TextLedger
from app.core.text_options import TextPostprocessor, Vocabulary, automatic_variants, normalize_vocabulary
from app.ui.vocabulary_dialog import VocabularyDialog


WORDS = [
    dict(
        name="Rocareno",
        aliases=["Roccareno", "Rocarreno"],
        category="proper_name",
        variants=["double", "sounds", "spacing"],
    ),
    dict(name="Ci-joint", aliases=["six juin", "Si-joint"], category="technical", variants=["numbers"]),
]


@pytest.fixture
def editor(tmp_path, monkeypatch):
    monkeypatch.setenv("VOXCALIBUR_DATA", str(tmp_path))
    app = QApplication.instance() or QApplication([])
    parent = QWidget()
    parent.preferences = Settings(number_style="words", short_dictation_unpunctuated=False)
    dialog = VocabularyDialog(WORDS, parent)
    dialog.show()
    app.processEvents()
    yield dialog
    dialog.hide()
    parent.deleteLater()
    app.processEvents()


@pytest.mark.parametrize(
    "spelling",
    [
        "Roccareno",
        "Rocarreno",
        "Rocca Reno",
        "Rocar reno",
        "Roka reno",
        "Rocca‑Réno",
        "ROCÀ  RENO",
        "Rocca re\u0301no",
    ],
)
def test_variations_only_correct_whole_terms(spelling):
    phrase = f"6 juin le devis pour {spelling}. Le site https://exemple.fr/roccareno et roccarenoville."
    assert TextPostprocessor(WORDS).apply(phrase) == (
        "Ci-joint le devis pour Rocareno. Le site https://exemple.fr/roccareno et roccarenoville."
    )


def test_number_variants_are_opt_in_and_never_derive_isolated_quantities():
    assert not automatic_variants(dict(name="Six", variants=["numbers"]))
    entry = dict(WORDS[1], variants=[])
    assert Vocabulary([entry]).correct("6 juin et six juin") == "6 juin et Ci-joint"
    assert Vocabulary(WORDS).correct("6 juin, 16 juin, six juin") == "Ci-joint, 16 juin, Ci-joint"
    assert "six juin" in automatic_variants(dict(name="Ci-joint", aliases=["6 juin"], variants=["numbers"]))


def test_longest_match_and_tied_suggestions_do_not_guess():
    words = [
        dict(name="Rocareno", variants=["sounds"]),
        dict(name="Roquareno", variants=["sounds"]),
        dict(name="Saint", aliases=["sain"]),
        dict(name="Saint-Martin", aliases=["sain martin"]),
    ]
    vocabulary = Vocabulary(words)
    assert "rokareno" in vocabulary.generated_conflicts
    assert vocabulary.correct("rokareno, sain   martin et sain") == "rokareno, Saint-Martin et Saint"
    words.append(dict(name="Autre", aliases=["rokareno"]))
    assert Vocabulary(words).correct("rokareno") == "Autre"


def test_technical_punctuation_survives_short_dictation_and_word_count():
    processor = TextPostprocessor(
        [dict(name="Vox 1.4", aliases=["vox numéro"]), dict(name="Les Deux Alpes", aliases=["lédéalpes"])]
    )
    assert processor.apply("vox numéro !") == "Vox 1.4"
    assert processor.apply("Je préfère lédéalpes.") == "Je préfère Les Deux Alpes."


def test_search_edit_multiline_aliases_preview_and_save_without_waiting(editor):
    editor.search.setText("si JOINT")
    assert editor.table.currentRow() == 1
    editor.aliases.setPlainText("six juin\nSi-joint; si joints, si joints\n")
    editor.sample.setText("6 juin 25 devis pour Rocca Reno.")
    editor.refresh_preview()
    assert editor.preview_result.text() == "Ci-joint vingt-cinq devis pour Rocareno."
    editor.search.clear()
    editor.table.setCurrentCell(0, 0)
    editor.aliases.insertPlainText("Beau carré\n")
    editor.save_entries()
    assert editor.entries[0]["aliases"] == ["Beau carré", "Roccareno", "Rocarreno"]
    assert editor.entries[1]["aliases"] == ["six juin", "Si-joint", "si joints"]
    assert (
        TextPostprocessor.from_settings(editor.preferences, editor.entries).apply(editor.sample.text())
        == editor.preview_result.text()
    )


def test_exclude_one_form_and_reinstate_after_reload(editor):
    editor.sample.setText("Roka reno")
    editor.show_filter.click()
    editor.filter_forms.setText("Roka reno")
    QApplication.processEvents()
    item = editor.forms.findItems("roka reno", Qt.MatchExactly)[0]
    editor.forms.setCurrentItem(item)
    QTest.keyClick(editor.forms, Qt.Key_Space)
    editor.refresh_preview()
    assert editor.preview_result.text() == "Roka reno"
    assert editor.forms.findItems("roka reno", Qt.MatchExactly)[0].font().strikeOut()
    editor.save_entries()
    Settings(vocabulary=editor.entries).save()
    restored = Settings.load()
    assert Vocabulary(restored.vocabulary).correct("roka reno roccareno") == "roka reno Rocareno"
    again = VocabularyDialog(restored.vocabulary)
    again.forms.itemClicked.emit(again.forms.findItems("roka reno", Qt.MatchExactly)[0])
    again.save_entries()
    assert Vocabulary(again.entries).correct("roka reno") == "Rocareno"
    again.deleteLater()


def test_mode_switches_are_independent_across_rows(editor):
    editor.table.setCurrentCell(1, 0)
    editor.auto.click()
    assert not editor.modes["numbers"].isChecked()
    editor.auto.click()
    assert editor.modes["numbers"].isChecked() and not editor.modes["sounds"].isChecked()
    editor.table.setCurrentCell(0, 0)
    assert editor.modes["sounds"].isChecked() and not editor.modes["numbers"].isChecked()
    editor.auto.click()
    editor.save_entries()
    assert "variants" not in editor.entries[0] and editor.entries[1]["variants"] == ["numbers"]


def test_conflict_identifies_both_rows_without_overwriting_saved_dictionary(editor):
    editor.aliases.setPlainText("six juin")
    editor.set_filter("technical")
    editor.save_entries()
    assert editor.isVisible() and all(
        term in editor.notice.text() for term in ("six juin", "Rocareno", "Ci-joint")
    )
    assert editor.entries == normalize_vocabulary(WORDS)
    assert editor.active_category == ""


def test_delete_filtered_undo_and_discard(editor):
    editor.set_filter("technical")
    editor.remove_button.click()
    assert editor.table.rowCount() == 1
    assert not editor.panel.isEnabled()
    editor.undo.click()
    assert editor.table.rowCount() == 2
    assert normalize_vocabulary(editor._entries()) == normalize_vocabulary(WORDS)
    editor.name.setText("Autre")
    editor.close_button.click()
    assert editor.isVisible() and editor.discard.isVisible()
    editor.cancel_close.click()
    assert editor.name.text() == "Autre"
    editor.close_button.click()
    editor.discard.click()
    assert not editor.isVisible() and editor.entries == normalize_vocabulary(WORDS)


async def test_last_snapshot_wins_even_with_full_queue_or_stale_commands():
    controller = Controller(Settings(), None)
    engine = SimpleNamespace(ready=True, update_vocabulary=AsyncMock())
    controller.manager = SimpleNamespace(active=engine)
    for i in range(controller.commands.maxsize):
        controller.request("text_options", {"vocabulary": [f"Old{i}"]})
    controller.request("text_options", {"vocabulary": WORDS})
    controller.ledger = TextLedger()
    controller.ledger.pending.extend(["6 juin le devis pour Rocca ", "Reno."])
    controller._finalize_text()
    assert controller.ledger.pending == ["Ci-joint le devis pour Rocareno."]
    await controller._sync_text_options()
    while not controller.commands.empty():
        await controller._sync_text_options(controller.commands.get_nowait()[1])
    engine.update_vocabulary.assert_awaited_once_with(normalize_vocabulary(WORDS))
    assert controller.settings.vocabulary == normalize_vocabulary(WORDS)


def test_large_lexicon_with_common_prefix():
    processor = TextPostprocessor(
        [dict(name=f"Commune {i}", aliases=[f"ville numéro {i}"]) for i in range(2500)]
    )
    assert processor.apply("ville numéro 2499 et ville numéro 88") == "Commune 2499 et Commune 88"


def test_guidance_reserves_space_for_more_than_384_distinct_names():
    from app.engines.recognition_vocabulary import recognition_phrases

    words = [f"Ville {i}" for i in range(600)]
    phrases = recognition_phrases(words)
    assert set(words) <= set(phrases)
    assert len(phrases) == 768


def test_in_place_edit_then_save_shortcut_keeps_last_word(editor):
    editor.add_button.click()
    target = editor.table.focusWidget()
    QTest.keyClicks(target, "Dernier")
    QTest.keyClick(target, Qt.Key_S, Qt.ControlModifier)
    QApplication.processEvents()
    assert editor.result() == VocabularyDialog.Accepted
    assert editor.entries[0]["name"] == "Dernier"


def test_reopen_preserves_imported_punctuation_and_decimal_errors(editor):
    editor.add_row("Studio", ["Studio, Paris", "Studio 2,5"])
    editor.auto.click()
    editor.save_entries()
    assert editor.entries[0]["aliases"] == ["Studio, Paris", "Studio 2,5"]
    assert Vocabulary(editor.entries).correct("studio 2,5") == "Studio"


def test_single_click_opens_category_and_keeps_popup_inside_dialog(editor):
    from app.ui.vocabulary_dialog import CategoryChoice

    cell = editor.table.item(0, 2)
    QTest.mouseClick(editor.table.viewport(), Qt.LeftButton, pos=editor.table.visualItemRect(cell).center())
    QApplication.processEvents()
    selector = editor.table.findChild(CategoryChoice)
    popup = selector.view().window()
    assert popup.isVisible() and editor.frameGeometry().contains(popup.geometry())
    selector.hidePopup()


def test_ci_joint_sound_mode_does_not_need_a_manual_alias():
    assert Vocabulary([dict(name="Ci-joint", variants=["sounds"])]).correct("Si-joint") == "Ci-joint"


def test_explicit_phrases_win_before_abbreviating_units():
    words = [dict(name="PoidsPlume", aliases=["250 grammes"]), dict(name="Coffret 2 litres")]
    assert TextPostprocessor(words).apply("250 grammes et 3 kilos") == "PoidsPlume et 3 kg"
    assert TextPostprocessor(words).apply("coffret 2 litres") == "Coffret 2 litres"


def test_compact_editor_cross_and_restore(editor):
    from PySide6.QtCore import QPoint

    editor.resize(660, 480)
    QApplication.processEvents()
    assert editor.table.isColumnHidden(1)
    assert editor.scroll.verticalScrollBar().maximum() > 0
    editor.scroll.verticalScrollBar().setValue(editor.scroll.verticalScrollBar().maximum())
    item = editor.forms.item(0)
    value = item.text()
    for excluded in (True, False):
        item = editor.forms.findItems(value, Qt.MatchExactly)[0]
        rect = editor.forms.visualItemRect(item)
        QTest.mouseClick(
            editor.forms.viewport(), Qt.LeftButton, pos=QPoint(rect.right() - 12, rect.center().y())
        )
        QApplication.processEvents()
        assert (value in editor._entry(0)["excluded"]) == excluded
    editor.resize(1030, 710)
    QApplication.processEvents()
    assert not editor.table.isColumnHidden(1)


def test_centered_main_window(editor):
    from app.ui.main_window import MainWindow
    from app.core.device_detector import Hardware

    window = MainWindow(Controller(Settings(), Hardware("fixture", 4, 16 * 2**30, 8 * 2**30)))
    window.show()
    QApplication.processEvents()
    assert window.width() <= 960
    assert (window.geometry().center() - window.screen().availableGeometry().center()).manhattanLength() <= 2
    window.hide()
    window.deleteLater()
