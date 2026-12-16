"""Frameless, keyboard-accessible information panel."""
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QDialog, QLabel, QPushButton
from app import __version__
from app.ui.caption_button import CaptionButton
from app.ui.premium import asset


class AboutDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent, Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(608, 342)
        t = parent.t
        self.setWindowTitle(t("À propos") + " — Voxcalibur")
        self.art = QPixmap(str(asset("about.png")))
        close = CaptionButton(True)
        close.setParent(self)
        close.move(551, 23)
        close.setAccessibleName(t("Fermer"))
        close.setToolTip(t("Fermer"))
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)

        def caption(text, y, height, style):
            line = QLabel(text, self)
            line.setGeometry(246, y, 332, height)
            line.setAlignment(Qt.AlignCenter)
            line.setAttribute(Qt.WA_TransparentForMouseEvents)
            line.setStyleSheet("background:transparent;border:none;" + style)

        caption(t("À propos").upper(), 63, 24, "font:600 12px 'Segoe UI';letter-spacing:3px;color:#edb568")
        caption("Voxcalibur", 91, 60, "font:46px Georgia;color:#fff0d3")
        caption("Version " + __version__, 151, 24, "font:14px Georgia;color:#ffc878")
        caption(t("Dictée locale hors ligne."), 190, 30, "font:16px 'Segoe UI';color:#fff1dc")
        done = QPushButton(t("Fermer"), self)
        done.setGeometry(346, 248, 132, 40)
        done.setCursor(Qt.PointingHandCursor)
        done.setDefault(True)
        done.setStyleSheet("""
            QPushButton {border:1px solid #d99748;border-radius:8px;color:#ffe9bf;
            font:600 14px 'Segoe UI';padding:0;
            background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #62330e,stop:1 #281305)}
            QPushButton:hover {background:#773b0d;border-color:#ffe39c}
            QPushButton:pressed {background:#301706}
        """)
        done.clicked.connect(self.accept)
        done.setFocus()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.windowHandle().startSystemMove()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 14, 14)
        painter.setClipPath(path)
        painter.drawPixmap(self.rect(), self.art)
