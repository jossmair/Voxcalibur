"""Compact copper tray menu. Actions retain QMenu's native keyboard behavior."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QMenu
from PySide6.QtGui import QPainterPath
from app.ui.premium import asset


def menu_icon(name):
    icon = QIcon()
    for mode, color in ((QIcon.Normal, "#ffca78"), (QIcon.Disabled, "#766b62")):
        image = QPixmap(40, 40)
        image.setDevicePixelRatio(2)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(color), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if name == "open":
            painter.drawRoundedRect(QRectF(2.5, 3.5, 15, 13), 2, 2)
            painter.drawLine(3, 7, 17, 7)
            painter.drawPoint(5, 5)
        elif name == "hub":
            painter.drawEllipse(QRectF(3, 3, 14, 14))
            painter.drawEllipse(QRectF(7, 7, 6, 6))
            painter.drawLine(10, 1, 10, 4)
            painter.drawLine(10, 16, 10, 19)
        elif name == "microphone":
            painter.drawRoundedRect(QRectF(7, 1, 6, 11), 3, 3)
            painter.drawArc(QRectF(4, 3, 12, 12), 180 * 16, 180 * 16)
            painter.drawLine(10, 15, 10, 18)
            painter.drawLine(7, 18, 13, 18)
        elif name == "copy":
            painter.drawRoundedRect(QRectF(6.5, 6.5, 10, 11), 1.5, 1.5)
            painter.drawLine(3, 13, 3, 3)
            painter.drawLine(3, 3, 12, 3)
        elif name == "quit":
            painter.drawArc(QRectF(3, 3, 14, 14), 135 * 16, 270 * 16)
            painter.drawLine(10, 1, 10, 9)
        painter.end()
        icon.addPixmap(image, mode)
    return icon


class TrayMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TrayMenu")
        self.setWindowFlag(Qt.FramelessWindowHint, True)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumWidth(294)
        self.backdrop = QPixmap(str(asset("about.png")))
        self.setStyleSheet("""
            QMenu#TrayMenu {
                background: transparent; border: none; padding: 12px;
                color: #f5e9df; font: 10pt 'Segoe UI';
            }
            QMenu#TrayMenu::item {
                padding: 11px 16px 11px 12px; margin: 2px 0;
                border: none; border-radius: 7px;
                background: transparent; color: #f5e9df;
            }
            QMenu#TrayMenu::item:selected { background: rgba(135,78,22,165); color: #ffe2c7; }
            QMenu#TrayMenu::item:disabled { color: #c0ab92; }
            QMenu#TrayMenu::separator {
                height: 1px; background: #986839; margin: 6px 12px;
            }
            QMenu#TrayMenu::icon { padding-left: 10px; }
        """)

    def add_command(self, text, icon_name, callback):
        action = self.addAction(menu_icon(icon_name), text)
        action.setIconVisibleInMenu(True)
        action.triggered.connect(callback)
        return action

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        panel = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        path = QPainterPath()
        path.addRoundedRect(panel, 13, 13)
        painter.setClipPath(path)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.save()
        painter.translate(self.width(), 0)
        painter.scale(-1, 1)
        painter.drawPixmap(self.rect(), self.backdrop)
        painter.restore()
        veil = QLinearGradient(0, 0, self.width(), 0)
        veil.setColorAt(0, QColor(18, 11, 6, 185))
        veil.setColorAt(.62, QColor(20, 12, 6, 214))
        veil.setColorAt(1, QColor(19, 10, 4, 97))
        painter.fillPath(path, veil)
        painter.setClipping(False)
        painter.setPen(QPen(QColor("#c48d49"), 1))
        painter.drawPath(path)
        painter.end()
        super().paintEvent(event)
