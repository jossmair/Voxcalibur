"""Number formatting choices, with one active row and keyboard navigation."""

from PySide6.QtCore import QPoint, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame, QPushButton, QVBoxLayout

from app.ui.preferences import ChoiceBox


class NumberMenu(QFrame):
    def __init__(self, owner):
        super().__init__(owner, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.owner = owner
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(2)
        self.rows = []
        for i in range(owner.count()):
            row = QPushButton()
            row.setCursor(Qt.PointingHandCursor)
            row.setCheckable(True)
            row.setFixedHeight(36)
            row.setStyleSheet("""
                QPushButton {border:none;outline:0;background:transparent;text-align:left;
                    padding:0 12px;color:#fff4df;font:14px 'Segoe UI';border-radius:6px}
                QPushButton:checked {background:#553317;color:#ffdc9e;font-weight:600}
                QPushButton:focus, QPushButton:hover {background:#70451f;color:white}
            """)
            row.clicked.connect(lambda _, index=i: self.choose(index))
            layout.addWidget(row)
            self.rows.append(row)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#c39054"), 1))
        p.setBrush(QColor("#1c130d"))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)

    def choose(self, index):
        self.hide()
        self.owner.setCurrentIndex(index)
        self.owner.activated.emit(index)

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            self.hide()
            return
        current = next((i for i, b in enumerate(self.rows) if b.hasFocus()), self.owner.currentIndex())
        if key in (Qt.Key_Return, Qt.Key_Enter):
            self.choose(current)
            return
        indices = {Qt.Key_Up: current - 1, Qt.Key_Down: current + 1, Qt.Key_Home: 0, Qt.Key_End: -1}
        if key in indices:
            self.rows[indices[key] % len(self.rows)].setFocus()
        else:
            super().keyPressEvent(event)


class NumberChoice(ChoiceBox):
    popup = None

    def showPopup(self):
        if self.popup is None:
            self.popup = NumberMenu(self)
        menu = self.popup
        for i, row in enumerate(menu.rows):
            row.setChecked(i == self.currentIndex())
            row.setText(("✓   " if row.isChecked() else "      ") + self.itemText(i))
            row.setAccessibleName(self.itemText(i))
        menu.setFixedSize(max(192, self.width()), menu.layout().sizeHint().height())
        bounds = self.screen().availableGeometry().adjusted(5, 5, -5, -5)
        pos = self.mapToGlobal(QPoint(0, self.height() + 4))
        if pos.y() + menu.height() > bounds.bottom():
            pos = self.mapToGlobal(QPoint(0, -menu.height() - 4))
        menu.move(max(bounds.left(), min(pos.x(), bounds.right() - menu.width())), max(bounds.top(), pos.y()))
        menu.show()
        menu.rows[self.currentIndex()].setFocus(Qt.PopupFocusReason)

    def hidePopup(self):
        if self.popup is not None:
            self.popup.hide()
        super().hidePopup()
