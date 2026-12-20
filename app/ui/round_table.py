"""Native controls aligned with the supplied 1448 × 1086 artwork."""

from PySide6.QtCore import QRect, Qt
from app.ui.caption_button import CaptionButton
from PySide6.QtGui import QPainterPath, QColor, QPainter, QPixmap, QRadialGradient
from PySide6.QtWidgets import QPushButton
from app.ui.premium import Chrome, asset
from app.ui.interface import Corner, localized_surface


class CloseButton(CaptionButton):
    def paintEvent(self, event):
        QPushButton.paintEvent(self, event)


class RoundTable(Chrome):
    def __init__(self, window):
        super().__init__(window)
        self.art = QPixmap(str(asset("round-table.png")))
        self.level = 0
        self.items = []
        self.actions_ui = []

    def bind(self, w):
        panel = w.preferences_panel

        def place(widget, rect, parent=panel):
            widget.setParent(parent)
            self.items.append((widget, rect))
            return widget

        def action(name, rect, callback, parent=self):
            button = place(CloseButton(True) if name == "Masquer" else QPushButton(), rect, parent)
            button.setAccessibleName(name)
            button.setFocusPolicy(Qt.ClickFocus if parent is self else Qt.StrongFocus)
            button.setToolTip(name)
            button.setCursor(Qt.PointingHandCursor)
            button.setStyleSheet("""
                QPushButton {background:transparent; border:none; padding:0}
                QPushButton:hover {background:rgba(255,176,68,34)}
                QPushButton:focus {background:rgba(255,176,68,24);border:none;outline:0}
                QPushButton:pressed {background:rgba(255,162,50,68)}
            """)
            self.actions_ui.append((button, name))
            button.clicked.connect(callback)
            return button

        w.caption_buttons = [
            action("Réduire", (1250, 26, 48, 44), w.showMinimized),
            action("Agrandir ou restaurer", (1308, 26, 50, 44), w.toggle_size),
            action("Masquer", (1366, 26, 49, 44), w.hide),
        ]

        def speak():
            w.controller.request("toggle")

        action("Dictée locale", (26, 245, 222, 65), lambda: self.mic.setFocus())
        action("Dictionnaire", (28, 315, 219, 60), w.edit_vocabulary)
        action("Préférences", (28, 380, 219, 60), w.edit_preferences)
        action("À propos", (28, 474, 219, 60), w.about)
        self.mic = action("Démarrer ou arrêter la dictée", (316, 292, 170, 114), speak)
        place(w.status, (524, 302, 650, 51), self)
        place(w.detail, (526, 353, 670, 34), self)
        place(w.notice, (302, 1001, 1050, 43), self)
        w.dictionary_button = action("Dictionnaire", (1104, 453, 280, 65), w.edit_vocabulary, panel)
        w.dictionary_button.setStyleSheet("""
            QPushButton {border:none;background:transparent;outline:0;padding:0}
            QPushButton:hover, QPushButton:focus {background:rgba(255,189,86,24);border-radius:18px}
            QPushButton:pressed {background:rgba(255,189,86,44);border-radius:18px}
        """)
        place(w.trigger_key, (420, 579, 397, 47))
        place(w.number_style, (969, 579, 399, 47))
        place(w.units, (750, 683, 71, 41))
        place(w.startup, (1295, 683, 71, 41))
        place(w.language, (420, 802, 397, 46))
        place(w.gpu, (1300, 790, 72, 42))
        place(w.short_punctuation, (1294, 903, 72, 42))
        self.corners = [Corner(self, x, y) for x in (-1, 1) for y in (-1, 1)]
        self.mic.setFocusPolicy(Qt.StrongFocus)
        self.arrange()

    def arrange(self):
        if not self.items:
            return
        for corner in self.corners:
            corner.move(
                self.width() - 21 if corner.xsign > 0 else 0, self.height() - 21 if corner.ysign > 0 else 0
            )
        w = self.window()
        panel = w.preferences_panel
        sx, sy = self.width() / 1448, self.height() / 1086
        scale = min(sx, sy)

        def rect(x, y, width, height):
            return QRect(round(x * sx), round(y * sy), round(width * sx), round(height * sy))

        panel.setGeometry(rect(282, 432, 1132, 568))
        for widget, box in self.items:
            target = rect(*box)
            if widget.parent() is panel:
                target.translate(-panel.pos())
            if isinstance(widget, CloseButton):
                target.setX(target.center().x() - 15)
                target.setWidth(32)
            widget.setFixedSize(target.size())
            widget.move(target.topLeft())
        w.status.setStyleSheet(f"font:bold {round(38 * scale)}px Georgia;color:#fff0d6")
        w.detail.setStyleSheet(f"font:{round(23 * scale)}px Georgia;color:#fffaf0")
        w.notice.setStyleSheet(
            f"background:#251308;color:#ffd2a0;font:{max(11, round(16 * scale))}px 'Segoe UI';padding:0"
        )
        panel.setStyleSheet(
            """
            QComboBox {background:#100b07;border:1px solid #ba8348;border-radius:6px;
                padding:0 28px 0 10px; min-width:0;color:#fff6e8;font:%dpx 'Segoe UI'}
            QComboBox:hover,QComboBox:focus {border-color:#ffce78;background:#241408}
        """
            % max(12, round(21 * scale))
        )

    def resizeEvent(self, event):
        self.arrange()

    def mouseDoubleClickEvent(self, event):
        if event.position().y() < self.height() * 0.26:
            self.window().toggle_size()

    def set_level(self, value):
        self.level = min(1.0, max(0.0, value * 14))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.scale(self.width() / 1448, self.height() / 1086)
        outline = QPainterPath()
        outline.addRoundedRect(0, 0, 1448, 1086, 20, 20)
        p.setClipPath(outline)
        language = self.window().preferences.ui_language
        if getattr(self, "surface_language", None) != language:
            self.surface = localized_surface(self.art, self.window().t if language != "fr" else None)
            self.surface_language = language
        p.drawPixmap(0, 0, self.surface)
        if self.window().preferences.mic_glow and self.window().state_name == "Écoute…":
            glow = QRadialGradient(400, 351, 80)
            glow.setColorAt(0, QColor(255, 190, 66, round(65 + 145 * self.level)))
            glow.setColorAt(1, Qt.transparent)
            p.fillRect(320, 271, 160, 160, glow)
