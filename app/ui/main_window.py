"""One screen with compact amber preferences and no transcript panel."""

from dataclasses import replace
from PySide6.QtCore import QEvent, QProcess, QSignalBlocker, Qt, Signal, QTimer
from PySide6.QtWidgets import QMainWindow, QWidget
from app.ui.round_table import RoundTable
from app.ui.interface import Options, translator
from app.core import autostart
from app.core.hotkeys import TRIGGER_KEYS, trigger_spec
from app.ui.premium import label
from app.ui.preferences import Toggle
from app.ui.number_picker import NumberChoice
from app.core.languages import LANGUAGES
from app.ui.key_picker import TriggerChoiceBox
from app.ui.language_picker import LanguageChoiceBox
from app.ui.about_dialog import AboutDialog
from app.ui.vocabulary_dialog import VocabularyDialog


class MainWindow(QMainWindow):
    trigger_changed = Signal(str)
    portable_update = Signal(str)
    dictionary_saved = Signal()

    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.preferences = replace(controller.settings)
        self.state_name = "Préparation…"
        self.setWindowTitle("Voxcalibur")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAutoFillBackground(False)
        scene = RoundTable(self)
        self.setCentralWidget(scene)
        self.setMinimumSize(680, 510)
        area = self.screen().availableGeometry()
        width = max(680, min(960, int(area.width() * .85), int(area.height() * 1.1)))
        self.resize(width, width * 3 // 4)
        self.move(area.center() - self.rect().center())
        self.preferences_panel = QWidget(scene)
        self.status = label("Chargement…", "PageTitle")
        self.detail = label("Initialisation du moteur.", "Subtitle")
        self.notice = label("", "Notice")
        self.notice.setWordWrap(True)
        self.notice.hide()
        self.trigger_key = TriggerChoiceBox()
        self.trigger_key.setAccessibleName("Touche de déclenchement")
        for identity, name, vk in TRIGGER_KEYS:
            self.trigger_key.addItem(name, identity)
        self.trigger_key.setCurrentIndex(max(0, self.trigger_key.findData(self.preferences.trigger_key)))
        self.trigger_key.currentIndexChanged.connect(self.save_trigger)
        self.number_style = NumberChoice()
        self.number_style.setAccessibleName("Écriture des nombres")
        for name, identity in (
            ("Tel que dicté", "original"),
            ("En chiffres", "digits"),
            ("En lettres", "words"),
        ):
            self.number_style.addItem(name, identity)
        self.number_style.setCurrentIndex(max(0, self.number_style.findData(self.preferences.number_style)))
        self.number_style.currentIndexChanged.connect(self.save_text_options)
        self.units = Toggle("Abréger les unités")
        self.units.setChecked(self.preferences.abbreviate_units)
        self.units.toggled.connect(self.save_text_options)
        self.startup = Toggle("Lancer avec Windows")
        self.startup.setChecked(self.preferences.autostart)
        self.startup.toggled.connect(self.save_startup)
        self._startup_package = autostart.is_packaged()
        self._startup_process = None
        if self._startup_package:
            self.startup.setEnabled(False)
            QTimer.singleShot(0, self.refresh_startup)
        self.language = LanguageChoiceBox()
        self.language.setAccessibleName("Langue de dictée")
        for code, name in LANGUAGES:
            self.language.addItem(name, code)
        self.language.setCurrentIndex(max(0, self.language.findData(self.preferences.language)))
        self.language.currentIndexChanged.connect(self.save_engine_options)
        hint = label("Reconnaissance automatique par Parakeet", "PreferenceHint")
        hint.setToolTip(
            "Le modèle Ultra détecte la langue dans l’audio ; ce choix ne force pas son décodage."
        )
        self.language.setToolTip(hint.toolTip())
        hint.deleteLater()
        self.gpu = Toggle("Booster avec la carte graphique")
        self.gpu.setChecked(self.preferences.acceleration != "cpu")
        self.gpu.toggled.connect(self.save_engine_options)
        self.short_punctuation = Toggle("Supprimer la ponctuation des dictées de moins de cinq mots")
        self.short_punctuation.setChecked(self.preferences.short_dictation_unpunctuated)
        self.short_punctuation.setToolTip(
            "Coché : supprime la ponctuation de phrase pour 1 à 4 mots. Décoché : conserve la ponctuation du moteur. Décimales, heures et liens sont préservés."
        )
        self.short_punctuation.toggled.connect(self.save_text_options)
        self.hardware_timer = QTimer(self)
        self.hardware_timer.setInterval(300)
        self.hardware_timer.timeout.connect(self.refresh_gpu)
        self.hardware_timer.start()
        self.refresh_gpu()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, self.preferences.always_on_top)
        scene.bind(self)
        self.translate_ui()
        controller.status.connect(self.set_state)
        controller.level.connect(scene.set_level)

    def edit_preferences(self):
        dialog = Options(self)
        if not dialog.exec():
            return
        candidate = replace(
            self.preferences,
            ui_language=dialog.code,
            mic_glow=dialog.glow.isChecked(),
            always_on_top=dialog.pin.isChecked(),
        )
        try:
            candidate.save()
        except OSError:
            self.show_error(self.t("Enregistrement impossible. Vos modifications restent ici ; réessayez."))
            return
        changed = candidate.always_on_top != self.preferences.always_on_top
        self.preferences = candidate
        for key in ("ui_language", "always_on_top", "mic_glow"):
            setattr(self.controller.settings, key, getattr(candidate, key))
        if changed:
            self.setWindowFlag(Qt.WindowStaysOnTopHint, candidate.always_on_top)
            self.show()
        self.translate_ui()

    def translate_ui(self):
        from PySide6.QtCore import QLocale

        self.t = t = translator(self.preferences.ui_language)
        for i, name in enumerate(("Tel que dicté", "En chiffres", "En lettres")):
            self.number_style.setItemText(i, t(name))
        for i, (_, name, _) in enumerate(TRIGGER_KEYS):
            self.trigger_key.setItemText(i, t(name))
        for i, (code, name) in enumerate(LANGUAGES):
            self.language.setItemText(
                i,
                name
                if self.preferences.ui_language == "fr"
                else t(name)
                if code == "auto"
                else QLocale(code).nativeLanguageName().capitalize(),
            )
        for control in (self.language, self.trigger_key):
            if control.popup is not None:
                control.popup.deleteLater()
                control.popup = None
        for button, name in self.centralWidget().actions_ui:
            button.setAccessibleName(t(name))
            button.setToolTip(t(name))
        self.set_state(self.state_name)

    def toggle_size(self):
        previous = getattr(self, "_normal_rect", None)
        if previous is not None:
            self.setGeometry(previous)
            self._normal_rect = None
            return
        self._normal_rect = self.geometry()
        area = self.screen().availableGeometry()
        width = min(area.width(), area.height() * 4 // 3)
        self.resize(width, width * 3 // 4)
        self.move(area.center() - self.rect().center())

    def about(self):
        AboutDialog(self).exec()

    def refresh_gpu(self):
        hardware = self.controller.hardware
        if getattr(hardware, "pending_detection", False):
            self.gpu.setEnabled(False)
            return
        from app.services.engine_manager import choose_backend

        try:
            compatible = (
                bool(hardware.gpus) and choose_backend("parakeet", "gpu", hardware, probe=False) != "cpu"
            )
        except RuntimeError:
            compatible = False
        self.gpu.blockSignals(True)
        self.gpu.setChecked(compatible and self.preferences.acceleration != "cpu")
        self.gpu.blockSignals(False)
        self.gpu.setEnabled(compatible)
        self.gpu.setToolTip("Utilise CUDA ou Vulkan si compatible, sinon le processeur.")
        self.hardware_timer.stop()

    def save_engine_options(self, *_):
        candidate = replace(
            self.preferences,
            language=self.language.currentData(),
            acceleration="auto" if self.gpu.isChecked() else "cpu",
        )
        try:
            candidate.save()
        except OSError:
            for control, value in ((self.language, self.language.findData(self.preferences.language)),):
                control.blockSignals(True)
                control.setCurrentIndex(value)
                control.blockSignals(False)
            self.gpu.blockSignals(True)
            self.gpu.setChecked(self.preferences.acceleration != "cpu" and self.gpu.isEnabled())
            self.gpu.blockSignals(False)
            self.show_error("Les réglages n’ont pas pu être enregistrés.")
            return
        self.preferences = candidate
        self.controller.request("configure", replace(candidate))

    def set_state(self, state):
        self.state_name = state
        key = self.t(trigger_spec(self.preferences.trigger_key)[1])
        title, description = {
            "Prêt": ("Prêt", self.t("{} pour parler.").format(key)),
            "Préparation…": ("Chargement…", "Initialisation du moteur."),
            "Écoute…": ("Écoute…", self.t("{} pour arrêter.").format(key)),
            "Traitement…": ("Transcription…", ""),
            "Erreur": ("Erreur", self.t("Réessayez avec {}.").format(key)),
            "Fermé": ("Fermé", "Microphone fermé."),
        }.get(state, (state, ""))
        self.centralWidget().update()
        self.status.setText(self.t(title))
        self.detail.setText(self.t(description))
        if state == "Écoute…":
            self.notice.hide()

    def show_error(self, message):
        self.notice.setText(message)
        self.notice.setToolTip(message)
        self.notice.show()

    def edit_vocabulary(self):
        dialog = VocabularyDialog(
            self.preferences.vocabulary,
            self,
            save_callback=lambda entries: self.save_text_options(vocabulary=entries),
        )
        if dialog.exec():
            self.dictionary_saved.emit()
        dialog.deleteLater()

    def save_text_options(self, *_, vocabulary=None):
        candidate = replace(
            self.preferences,
            number_style=self.number_style.currentData(),
            abbreviate_units=self.units.isChecked(),
            short_dictation_unpunctuated=self.short_punctuation.isChecked(),
            vocabulary=self.preferences.vocabulary if vocabulary is None else vocabulary,
        )
        try:
            candidate.save()
        except OSError:
            self.number_style.blockSignals(True)
            self.number_style.setCurrentIndex(self.number_style.findData(self.preferences.number_style))
            self.number_style.blockSignals(False)
            for toggle, checked in (
                (self.units, self.preferences.abbreviate_units),
                (self.short_punctuation, self.preferences.short_dictation_unpunctuated),
            ):
                toggle.blockSignals(True)
                toggle.setChecked(checked)
                toggle.blockSignals(False)
            self.show_error("Les modifications n’ont pas pu être enregistrées. Réessayez.")
            return False
        self.preferences = candidate
        self.controller.request(
            "text_options",
            {
                "vocabulary": candidate.vocabulary,
                "number_style": candidate.number_style,
                "abbreviate_units": candidate.abbreviate_units,
                "short_dictation_unpunctuated": candidate.short_dictation_unpunctuated,
            },
        )
        return True

    def save_trigger(self, *_):
        previous = self.preferences.trigger_key
        identity = self.trigger_key.currentData()
        self.preferences.trigger_key = identity
        try:
            self.preferences.save()
        except OSError:
            self.preferences.trigger_key = previous
            self.trigger_key.blockSignals(True)
            self.trigger_key.setCurrentIndex(self.trigger_key.findData(previous))
            self.trigger_key.blockSignals(False)
            self.show_error("La touche n’a pas pu être enregistrée.")
            return
        self.set_state(self.state_name)
        self.trigger_changed.emit(identity)

    def changeEvent(self, event):
        super().changeEvent(event)
        if (event.type() == QEvent.Type.ActivationChange and self.isActiveWindow()
                and getattr(self, "_startup_package", False)):
            self.refresh_startup()

    def refresh_startup(self):
        if self._startup_package and self._startup_process is None:
            self._run_startup_task("status")

    def _render_startup_task(self, state):
        checked = state.enabled if state is not None else False
        # The OS owns this preference for MSIX; do not write a second source of truth.
        with QSignalBlocker(self.startup):
            self.startup.setChecked(checked)
        self.startup.setEnabled(state is not None and not state.policy_managed)
        tooltip = ""
        if state is None:
            tooltip = "L’état du démarrage Windows est indisponible."
        elif state.policy_managed:
            tooltip = "Ce réglage est géré par Windows ou votre administrateur."
        elif state == autostart.StartupState.DISABLED_BY_USER:
            tooltip = "Réactivez Voxcalibur dans Paramètres Windows > Applications > Démarrage."
        self.startup.setToolTip(tooltip)

    def _run_startup_task(self, action):
        if self._startup_process is not None:
            return
        process = QProcess(self)
        self._startup_process = process
        timeout = QTimer(process)
        timeout.setSingleShot(True)
        self.startup.setEnabled(False)

        def finish(code=None):
            if self._startup_process is not process:
                return
            self._startup_process = None
            timeout.stop()
            try:
                state = autostart.packaged_state(code)
            except OSError:
                state = None
            self._render_startup_task(state)
            if action != "status" and state is None:
                self.show_error("Le réglage du démarrage Windows n’a pas pu être enregistré.")
            elif action == "enable" and state == autostart.StartupState.DISABLED_BY_USER:
                self.show_error("Réactivez Voxcalibur dans Paramètres Windows > Applications > Démarrage.")
            elif action != "status" and state.enabled != (action == "enable"):
                self.show_error("Ce réglage est géré par Windows ou votre administrateur." if state.policy_managed
                                else "Le réglage du démarrage Windows n’a pas pu être enregistré.")
            process.deleteLater()

        def expire():
            process.kill()
            finish()

        process.finished.connect(
            lambda code, status: finish(code if status == QProcess.ExitStatus.NormalExit else None)
        )
        process.errorOccurred.connect(
            lambda error: finish() if error == QProcess.ProcessError.FailedToStart else None
        )
        timeout.timeout.connect(expire)
        program, arguments = autostart.packaged_command(action)
        timeout.start(5000)
        process.start(program, arguments)

    def save_startup(self, enabled):
        if self._startup_package:
            self._run_startup_task("enable" if enabled else "disable")
            return
        previous = self.preferences.autostart
        try:
            autostart.set_enabled(enabled)
            self.preferences.autostart = enabled
            self.preferences.save()
        except OSError:
            try:
                autostart.set_enabled(previous)
            except OSError:
                pass
            self.preferences.autostart = previous
            self.startup.blockSignals(True)
            self.startup.setChecked(previous)
            self.startup.blockSignals(False)
            self.show_error("Le réglage du démarrage Windows n’a pas pu être enregistré.")

    def closeEvent(self, event):
        self.hide()
        event.ignore()
