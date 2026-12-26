from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from app.ui.premium import asset
from app.ui.work_area import available_area


class MicrophoneNotice(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.WindowDoesNotAcceptFocus | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.background = QPixmap(str(asset("notice.png")))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(23, 16, 105, 16)
        layout.setSpacing(4)
        self.title = QLabel()
        self.detail = QLabel()
        for label, style in ((self.title, "600 10pt 'Segoe UI'; color: #ffbf69"),
                             (self.detail, "12pt 'Segoe UI'; color: #fff3df")):
            label.setTextFormat(Qt.PlainText)
            label.setWordWrap(True)
            label.setStyleSheet("background: transparent; border: none; font: " + style)
            layout.addWidget(label)
        self.dismiss = QTimer(self)
        self.dismiss.setSingleShot(True)
        self.dismiss.timeout.connect(self.hide)

    def display(self, title, detail):
        screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
        area = available_area(screen)
        self.title.setText(title)
        self.detail.setText(detail)
        width = min(414, area.width() - 36)
        self.setFixedSize(width, max(108, self.layout().totalHeightForWidth(width)))
        self.move(area.right() + 1 - self.width() - 18, area.bottom() + 1 - self.height() - 18)
        self.show()
        self.raise_()
        self.dismiss.start(5000)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 19, 19)
        painter.fillPath(path, QColor("#190e08"))
        painter.setClipPath(path)
        painter.drawPixmap(self.rect(), self.background)
        painter.setClipping(False)
        painter.setPen(QPen(QColor("#de9847"), 1.4))
        painter.drawPath(path)
        painter.end()
