import html
import re

from PySide6.QtCore import Qt, QPoint, QSize, QTimer, QRectF, QSignalBlocker, QEvent
from PySide6.QtGui import (
    QColor,
    QPen,
    QPainter,
    QIcon,
    QPixmap,
    QPainterPath,
    QLinearGradient,
    QShortcut,
    QKeySequence,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QLineEdit,
    QPlainTextEdit,
    QLabel,
    QButtonGroup,
    QFrame,
    QGridLayout,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QSizeGrip,
    QSizePolicy,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QListView,
    QStyledItemDelegate,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.core.text_options import CATEGORY_LABELS, VOCABULARY_CATEGORIES, normalize_vocabulary
from app.core.text_options import automatic_variants, key, TextPostprocessor
from app.core.settings import Settings
from app.core.text import TextFormatter
from app.ui.caption_button import CaptionButton
from app.ui.preferences import ChoiceBox
from app.ui.premium import Chrome, asset
from app.ui.interface import translator


def category_icon(identity, color="#efbc76"):
    paths = {
        "errors": "M4 5h16M4 11h10M4 17h7M16 15l6 6M22 15l-6 6",
        "search": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M15 15l6 6",
        "plus": "M12 4v16 M4 12h16",
        "save": "M4 13l5 5L20 6",
        "remove": "M3 6h18 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7",
        "undo": "M8 3L2 9l6 6 M3 9h11a7 7 0 0 1 7 7v3",
        "edit": "M3 21l5-1L21 7l-4-4L4 16z M14 6l4 4",
        "arrow": "M3 12h17 M14 6l6 6-6 6",
        "test": "M2 12v1 M6 8v9 M10 3v18 M14 7v10 M18 9v6 M22 11v2",
        "variants": "M3 19L16 6l3 3L6 22z M13 9l3 3 M6 2v8 M2 6h8 M19 14v7 M15.5 17.5h7",
        "": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
        "proper_name": "M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M4 21v-2a8 6 0 0 1 16 0v2",
        "city": "M12 22S4 14 4 9a8 8 0 0 1 16 0c0 5-8 13-8 13z M15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
        "product": "M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10 M8 5l8 5",
        "technical": "M7 6l-5 6 5 6 M17 6l5 6-5 6 M14 3l-4 18",
    }
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{paths[identity]}" fill="none" stroke="{color}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    pix = QPixmap(48, 48)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    return QIcon(pix)


class CategoryChoice(ChoiceBox):
    def __init__(self, parent):
        super().__init__(parent)
        self.setMinimumWidth(0)
        self.setView(QListView())
        self.setStyleSheet("""
            QComboBox {min-width:0;background:#2c2118;color:#fff4df;border:1px solid #b98a53;padding:0 24px 0 8px}
            QListView {background:#201914;color:#fff6e8;border:none;outline:0;padding:4px}
            QListView::item {height:32px;padding:0 9px;min-height:0;border-radius:4px}
            QListView::item:selected {background:#67401e;color:#ffe8b9}
        """)
        popup = self.view().window()
        popup.setStyleSheet("QFrame {background:#201914;border:1px solid #956f43;padding:0}")
        popup.setWindowFlag(Qt.NoDropShadowWindowHint, True)

    def showPopup(self):
        if self.view().window().isVisible():
            return
        super().showPopup()
        popup = self.view().window()
        bounds = (
            self.window()
            .frameGeometry()
            .intersected(self.screen().availableGeometry())
            .adjusted(8, 8, -8, -8)
        )
        below = self.mapToGlobal(QPoint(0, self.height() + 2))
        top = self.mapToGlobal(QPoint(0, -2)).y()
        available = max(bounds.bottom() - below.y(), top - bounds.top())
        height = min(available, self.view().sizeHintForRow(0) * self.count() + 14)
        y = below.y() if below.y() + height <= bounds.bottom() else top - height
        width = min(bounds.width(), max(178, self.width()))
        popup.setGeometry(max(bounds.left(), min(below.x(), bounds.right() - width)), y, width, height)


class CategoryDelegate(QStyledItemDelegate):
    """Create the category selector only while editing a cell, even for large dictionaries."""

    def createEditor(self, parent, option, index):
        t = self.parent().window().t
        editor = CategoryChoice(parent)
        editor.setAccessibleName(t("Catégorie"))
        editor.addItem(t("À classer"), "")
        for identity, name in VOCABULARY_CATEGORIES:
            editor.addItem(t(name), identity)

        def finish():
            self.commitData.emit(editor)
            self.closeEditor.emit(editor)

        editor.activated.connect(finish)
        return editor

    def setEditorData(self, editor, index):
        editor.setCurrentIndex(max(0, editor.findData(index.data(Qt.UserRole) or "")))

    def setModelData(self, editor, model, index):
        identity = editor.currentData()
        model.setItemData(
            index,
            {
                int(Qt.DisplayRole): editor.currentText(),
                int(Qt.UserRole): identity,
                int(Qt.DecorationRole): category_icon(identity),
            },
        )

    def paint(self, painter, option, index):
        super().paint(painter, option, index)
        painter.save()
        painter.setPen(QPen(QColor("#bd8c5f"), 1.2, Qt.SolidLine, Qt.RoundCap))
        x, y = option.rect.right() - 13, option.rect.center().y()
        painter.drawLine(x - 3, y - 1, x, y + 2)
        painter.drawLine(x, y + 2, x + 3, y - 1)
        painter.restore()


def split_aliases(text):
    # French decimal commas are part of the alias (e.g. « version 2,5 »).
    parts = re.split(r"(?<!\d),|,(?!\d)|[;\n]+", text)
    return list(dict.fromkeys(part.strip() for part in parts if part.strip()))


class VariantCheck(QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        if self.isChecked():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(QColor("#321708"), 2, Qt.SolidLine, Qt.RoundCap))
            y = self.height() // 2
            painter.drawLine(4, y, 8, y + 4)
            painter.drawLine(8, y + 4, 15, y - 4)
            painter.end()


DICTIONARY_STYLE = """
QWidget {font:14px 'Segoe UI';color:#fff3e1;}
QLabel#Wordmark {font:600 11px 'Segoe UI';letter-spacing:3px;color:#ffca80;}
QLabel#Title {font:36px 'Georgia';color:#fff4db;}
QLabel#Section, QCheckBox#Generate {font:600 15px 'Segoe UI';color:#ffe3b5;}
QLabel#Empty {color:#bda58b;font:italic 16px 'Georgia';}
QLabel#Hint {font:13px 'Segoe UI';color:#d5bda3;}
QLabel#Warning {color:#ffd29c;font:600 13px 'Segoe UI';}
QLineEdit, QPlainTextEdit {background:#140f0c;color:#fff4e7;border:1px solid #735033;
    border-radius:7px;padding:4px 9px;selection-background-color:#97562b;placeholder-text-color:#bcaa9a;}
QLineEdit:focus,QPlainTextEdit:focus {border:1px solid #edac59;}
QLineEdit#Search {background:rgba(22,15,10,224);border:1px solid #92673d;}
QLineEdit#Search:focus {border-color:#ffbf67;}
QFrame#Panel {background:#241a14;border-radius:12px;border:1px solid #76502e;}
QFrame#Rule {background:#64442c;border:none;}
QTableWidget {background:#19120e;alternate-background-color:#211915;border:1px solid #77502f;
    border-radius:11px;outline:0;selection-background-color:#56321b;selection-color:#ffedc8;}
QTableWidget::item {border:0;border-bottom:1px solid #59402c;padding:0 6px;}
QTableWidget::item:selected {background:#56321b;color:#fff1d3;border-bottom:1px solid #96643b;}
QTableWidget::item:hover:!selected {background:#332317;}
QHeaderView {background:transparent;}
QHeaderView::section:first {border-top-left-radius:9px;}
QHeaderView::section:last {border-top-right-radius:9px;}
QHeaderView::section {background:#382517;color:#ffdca8;font:600 13px 'Segoe UI';
    border:none;border-bottom:1px solid #89572e;padding:0 6px;}
QCheckBox {spacing:7px;color:#f5dec3;font:13px 'Segoe UI';}
QCheckBox:disabled {color:#b4a08c;}
QCheckBox::indicator {width:16px;height:16px;border:1px solid #b88959;border-radius:4px;background:#130f0c;}
QCheckBox::indicator:checked {background:#fec16c;border:1px solid #ffe6a4;}
QCheckBox::indicator:disabled {background:#1b1411;border-color:#74573d;}
QPushButton {background:#302115;color:#ffe8ca;border-radius:8px;padding:0 14px;
    border:1px solid #8e6039;font:600 14px 'Segoe UI';}
QPushButton:hover {background:#4b301c;border-color:#eaaa5d;}
QPushButton:focus {border:1px solid #ffdc98;}
QPushButton:pressed {background:#1b120b;}
QPushButton:disabled {color:#af9582;border-color:#513824;background:#231913;}
QPushButton#Tab {padding:0 10px;background:transparent;color:#e5d3bf;border:none;
    border-bottom:2px solid transparent;border-radius:0;}
QPushButton#Tab:checked {color:#ffdc99;border-bottom:2px solid #ffb745;
    background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 rgba(110,69,32,0),stop:1 rgba(110,69,32,115));}
QPushButton#Tab:hover,QPushButton#Tab:focus {background:#382618;color:#fff5da;}
QPushButton#Save {border:1px solid #ffdd95;color:#261609;padding:0 24px;
    background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ffda92,stop:1 #ef9e3b);}
QPushButton#Save:hover {background:#ffdf98;}
QPushButton#Save:pressed {background:#ecaa51;}
QListWidget#Forms {background:transparent;border:none;outline:0;}
QListWidget#Forms::item {padding:2px 23px 2px 7px;border:1px solid #855b31;
    background:#38271a;border-radius:6px;}
QListWidget#Forms::item:hover,QListWidget#Forms::item:selected {border-color:#ffca7c;background:#50311b;}
QScrollBar:vertical {width:8px;background:#1a110c;}
QScrollBar::handle:vertical {background:#966333;border-radius:4px;min-height:20px;}
QToolTip {color:#fff0d6;background:#2c1e14;border:1px solid #94633a;padding:5px;}
"""


class DictionarySurface(Chrome):
    def __init__(self):
        super().__init__()
        self.art = QPixmap(str(asset("dictionary.png")))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 18, 18)
        p.setClipPath(path)
        base = QColor("#150f0b")
        p.fillPath(path, base)
        width = min(830, max(600, self.width() * 0.75))
        height = width / 3
        left = self.width() - width
        p.drawPixmap(QRectF(left, 134 - height * 0.88, width, height), self.art, QRectF(self.art.rect()))
        clear = QColor(21, 15, 11, 0)
        fade = QLinearGradient(left, 0, left + width * 0.39, 0)
        fade.setColorAt(0, base)
        fade.setColorAt(1, clear)
        p.fillRect(0, 0, self.width(), 200, fade)
        fade = QLinearGradient(0, 96, 0, 170)
        fade.setColorAt(0, clear)
        fade.setColorAt(1, base)
        p.fillRect(0, 0, self.width(), self.height(), fade)
        p.setPen(QPen(QColor("#b98040"), 1))
        p.drawLine(140, 25, 173, 25)
        p.drawLine(185, 25, 218, 25)
        p.translate(179, 25)
        p.rotate(45)
        p.drawRect(QRectF(-3, -3, 6, 6))
        p.resetTransform()
        p.setClipping(False)
        stroke = QLinearGradient(0, 0, self.width(), self.height())
        for stop, color in [(0, "#ffca7a"), (0.24, "#82512b"), (0.57, "#ce8742"), (1, "#714625")]:
            stroke.setColorAt(stop, QColor(color))
        p.setPen(QPen(stroke, 1.4))
        p.drawPath(path)
        p.end()


def label(text, style="Section"):
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    widget.setObjectName(style)
    return widget


def pictogram(name, size=18):
    widget = QLabel()
    widget.setPixmap(category_icon(name).pixmap(QSize(size, size), widget.devicePixelRatioF()))
    return widget


def button(text, icon, name=""):
    action = QPushButton(text)
    action.setObjectName(name)
    action.setAutoDefault(False)
    action.setCursor(Qt.PointingHandCursor)
    action.setIcon(category_icon(icon, "#301807" if name == "Save" else "#ffca80"))
    action.setIconSize(QSize(18, 18))
    action.setFixedHeight(39)
    return action


def field(placeholder):
    widget = QLineEdit()
    widget.setFixedHeight(35)
    widget.setPlaceholderText(placeholder)
    widget.setAccessibleName(placeholder)
    return widget


class FormDelegate(QStyledItemDelegate):
    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        size.setWidth(min(size.width() + 8, max(90, self.parent().viewport().width() - 12)))
        return size

    def paint(self, painter, option, index):
        super().paint(painter, option, index)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor("#ffcb82"), 1.5, Qt.SolidLine, Qt.RoundCap))
        painter.translate(option.rect.right() - 12, option.rect.center().y() + 0.5)
        if index.data(Qt.UserRole):
            painter.drawLine(-4, 0, 4, 0)
            painter.drawLine(0, -4, 0, 4)
        else:
            painter.drawLine(-3, -3, 3, 3)
            painter.drawLine(-3, 3, 3, -3)
        painter.restore()


class WordList(QTableWidget):
    def __init__(self, t):
        super().__init__(0, 3)
        self.t = t
        self.setWordWrap(False)
        self.setHorizontalHeaderLabels([t("Mot ou nom correct"), t("Erreurs habituelles"), t("Catégorie")])

    def resizeEvent(self, event):
        super().resizeEvent(event)
        width = self.viewport().width()
        narrow = width < 375
        self.setColumnHidden(1, narrow)
        self.setColumnWidth(0, max(80, width - 156) if narrow else int(width * 0.29))
        self.setColumnWidth(2, 156 if narrow else min(170, max(156, int(width * 0.3))))
        compact = width < 500
        self.horizontalHeaderItem(0).setText(self.t("Mot correct" if compact else "Mot ou nom correct"))
        self.horizontalHeaderItem(1).setText(self.t("Erreurs" if compact else "Erreurs habituelles"))

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.rowCount() or self.rowAt(0) < 0:
            painter = QPainter(self.viewport())
            painter.setPen(QColor("#d5bda3"))
            painter.drawText(
                self.viewport().rect(),
                Qt.AlignCenter,
                self.t("Aucun résultat") if self.rowCount() else self.t("Ajouter un mot"),
            )
            painter.end()
        elif self.rowCount() == 1 and not self.item(0, 0).text().strip() and not self.item(0, 1).text():
            painter = QPainter(self.viewport())
            area = self.viewport().rect().adjusted(0, self.rowHeight(0), 0, 0)
            center = area.center()
            category_icon("edit", "#ce9459").paint(painter, center.x() - 14, center.y() - 32, 28, 28)
            painter.setPen(QColor("#dbc4a9"))
            painter.drawText(
                area.translated(0, 18), Qt.AlignCenter, self.t("Saisissez votre premier mot à droite.")
            )
            painter.end()


class VocabularyDialog(QDialog):
    def __init__(self, entries, parent=None, save_callback=None):
        super().__init__(parent, Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet(DICTIONARY_STYLE)
        self.preferences = getattr(parent, "preferences", None) or Settings()
        self.t = t = translator(self.preferences.ui_language)
        self.setWindowTitle(t("Dictionnaire"))
        self.entries = normalize_vocabulary(entries)
        self.save_callback = save_callback
        self.active_category = ""
        self._deleted = []
        self._loading = True
        self._processor = None
        self._timer = QTimer(self, singleShot=True, interval=130)
        self._timer.timeout.connect(self.refresh_preview)

        wrapper = QVBoxLayout(self)
        wrapper.setContentsMargins(0, 0, 0, 0)
        surface = DictionarySurface()
        wrapper.addWidget(surface)
        self.surface_layout = layout = QVBoxLayout(surface)
        layout.setContentsMargins(24, 17, 24, 19)
        layout.setSpacing(11)
        self._header(layout)
        body = QHBoxLayout()
        body.setSpacing(15)
        layout.addLayout(body, 1)
        self._table(body)
        self._editor(body)
        self._footer(layout)
        self.grips = [QSizeGrip(self) for _ in range(4)]
        for grip in self.grips:
            grip.setFixedSize(15, 15)
            grip.setStyleSheet("background:transparent")
        self.setMinimumSize(660, 480)
        area = self.screen().availableGeometry()
        self.resize(min(1030, area.width() - 24), min(710, area.height() - 34))

        for entry in self.entries:
            self.add_row(
                entry["name"],
                entry["aliases"],
                entry.get("category", ""),
                first=False,
                modes=entry.get("variants", []),
                excluded=entry.get("excluded", []),
            )
        if not self.entries:
            self.add_row()
        self._loading = False
        self.set_filter("")
        self.refresh_preview()
        (self.search if self.entries else self.name).setFocus()
        QShortcut(QKeySequence.Find, self, activated=self.search.setFocus)
        QShortcut(QKeySequence.New, self, activated=lambda: self.add_row(edit=True))
        QShortcut(QKeySequence.Save, self, activated=self.save_entries)

    def _header(self, layout):
        t = self.t
        top = QHBoxLayout()
        title = QVBoxLayout()
        title.setSpacing(3)
        title.addWidget(label("VOXCALIBUR", "Wordmark"))
        title.addWidget(label(t("Dictionnaire"), "Title"))
        title.addSpacing(5)
        self.search = field(t("Rechercher un mot ou une erreur…"))
        self.search.setObjectName("Search")
        self.search.setClearButtonEnabled(True)
        self.search.addAction(category_icon("search"), QLineEdit.LeadingPosition)
        self.search.setFixedWidth(325)
        self.search.textChanged.connect(lambda: self.set_filter(self.active_category))
        title.addWidget(self.search)
        top.addLayout(title)
        top.addStretch()
        self.close_button = CaptionButton(True)
        self.close_button.setAccessibleName(t("Fermer le dictionnaire"))
        self.close_button.setToolTip(self.close_button.accessibleName())
        self.close_button.setAutoDefault(False)
        self.close_button.clicked.connect(self.reject)
        top.addWidget(self.close_button, 0, Qt.AlignTop)
        layout.addLayout(top)
        tabs = QHBoxLayout()
        tabs.setSpacing(2)
        group = QButtonGroup(self)
        self.tabs = {}
        for identity, caption in (("", "Tous"), *VOCABULARY_CATEGORIES):
            tab = button(t(caption), identity, "Tab")
            tab.setCheckable(True)
            tab.clicked.connect(lambda _, tag=identity: self.set_filter(tag))
            group.addButton(tab)
            tabs.addWidget(tab)
            self.tabs[identity] = tab
        tabs.addStretch()
        self.count = label("", "Hint")
        tabs.addWidget(self.count)
        layout.addLayout(tabs)

    def _table(self, body):
        t = self.t
        table = self.table = WordList(t)
        table.setItemDelegateForColumn(2, CategoryDelegate(table))
        table.setIconSize(QSize(16, 16))
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(46)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setEditTriggers(
            QAbstractItemView.DoubleClicked
            | QAbstractItemView.EditKeyPressed
            | QAbstractItemView.AnyKeyPressed
        )
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        header = table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setFixedHeight(39)
        header.setSectionResizeMode(QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        table.itemChanged.connect(self._item_changed)
        table.currentCellChanged.connect(self._show_entry)
        table.clicked.connect(self._clicked)
        body.addWidget(table, 57)

    def _editor(self, body):
        t = self.t
        self.panel = QFrame()
        self.panel.setObjectName("Panel")
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setMinimumWidth(344)
        self.scroll.setWidget(self.panel)
        body.addWidget(self.scroll, 43)
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(16, 12, 16, 10)
        layout.setSpacing(7)
        caption = QHBoxLayout()
        caption.setSpacing(8)
        caption.addWidget(pictogram("edit", 17))
        caption.addWidget(label(t("Mot ou nom correct")))
        caption.addStretch()
        layout.addLayout(caption)
        self.name = field(t("Saisissez le mot correct"))
        self.name.textChanged.connect(self._write_entry)
        layout.addWidget(self.name)
        errors = QHBoxLayout()
        errors.addWidget(pictogram("errors", 17))
        errors.addWidget(label(t("Erreurs habituelles")))
        errors.addStretch()
        errors.addWidget(label(t("Une erreur par ligne"), "Hint"))
        layout.addLayout(errors)
        self.aliases = QPlainTextEdit()
        self.aliases.setPlaceholderText(t("Ex. Boccareno") + "\nBocarreno")
        self.aliases.setAccessibleName(t("Erreurs habituelles"))
        self.aliases.setTabChangesFocus(True)
        self.aliases.setMinimumHeight(53)
        self.aliases.textChanged.connect(self._write_entry)
        layout.addWidget(self.aliases, 2)
        divider = QFrame()
        divider.setObjectName("Rule")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        row = QHBoxLayout()
        self.auto = VariantCheck(t("Variantes automatiques"))
        self.auto.setObjectName("Generate")
        self.auto.toggled.connect(self._toggle_auto)
        row.addWidget(self.auto)
        row.addWidget(pictogram("variants", 19))
        row.addStretch()
        layout.addLayout(row)
        grid = QGridLayout()
        grid.setVerticalSpacing(5)
        self.modes = {}
        for i, (mode, caption) in enumerate(
            (
                ("spacing", "Mots séparés ou collés"),
                ("double", "Consonnes doubles"),
                ("sounds", "Sons proches"),
                ("numbers", "Chiffres et lettres"),
            )
        ):
            option = VariantCheck(t(caption))
            option.toggled.connect(self._write_entry)
            if mode == "numbers":
                option.setToolTip(
                    t(
                        "Nombres en français dans une expression, par exemple six juin et 6 juin. Attention aux dates."
                    )
                )
            grid.addWidget(option, i // 2, i % 2)
            self.modes[mode] = option
        layout.addLayout(grid)
        self.filter_forms = field(t("Filtrer les variantes…"))
        self.filter_forms.addAction(category_icon("search"), QLineEdit.LeadingPosition)
        self.filter_forms.setClearButtonEnabled(True)
        self.filter_forms.setFixedHeight(29)
        self.filter_forms.textChanged.connect(self._filter_forms)
        self.filter_forms.hide()
        self.show_filter = button("", "search")
        self.show_filter.setFixedSize(29, 25)
        self.show_filter.setStyleSheet("padding:0;border:none")
        self.show_filter.setCheckable(True)
        self.show_filter.setAccessibleName(t("Filtrer les variantes…"))
        self.show_filter.setToolTip(self.show_filter.accessibleName())
        self.show_filter.toggled.connect(self._search_forms)
        row.addWidget(self.show_filter)
        self.hint = label("", "Hint")
        self.hint.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        layout.addWidget(self.filter_forms)
        layout.addWidget(self.hint)
        self.forms = QListWidget()
        self.forms.setObjectName("Forms")
        self.forms.setAccessibleName(t("Aperçu des variantes générées"))
        self.forms.setItemDelegate(FormDelegate(self.forms))
        self.forms.setViewMode(QListView.IconMode)
        self.forms.setMovement(QListView.Static)
        self.forms.setResizeMode(QListView.Adjust)
        self.forms.setSpacing(3)
        self.forms.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.forms.setMinimumHeight(86)
        self.forms.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.forms.setTextElideMode(Qt.ElideMiddle)
        self.forms.setCursor(Qt.PointingHandCursor)
        self.forms.itemClicked.connect(self._toggle_form)
        self.forms.installEventFilter(self)
        layout.addWidget(self.forms, 3)

    def _footer(self, layout):
        t = self.t
        preview = QFrame()
        preview.setObjectName("Panel")
        row = QHBoxLayout(preview)
        row.setContentsMargins(13, 9, 13, 9)
        row.addWidget(pictogram("test", 21))
        self.test_title = label(t("Tester le dictionnaire"))
        row.addWidget(self.test_title)
        self.sample = field(t("Texte reconnu par Parakeet"))
        self.sample.textChanged.connect(self._test_sample)
        self.preview_result = field(t("Texte après correction"))
        self.preview_result.setReadOnly(True)
        self.preview_result.setStyleSheet("color:#ffcf82;background:transparent;border:none;font-weight:600;")
        row.addWidget(self.sample, 1)
        row.addWidget(pictogram("arrow", 21))
        row.addWidget(self.preview_result, 1)
        layout.addWidget(preview)
        self.notice = label("", "Warning")
        self.notice.setWordWrap(True)
        self.notice.hide()
        layout.addWidget(self.notice)
        actions = QHBoxLayout()
        actions.setSpacing(9)
        self.add_button = button(t("Ajouter un mot"), "plus")
        self.add_button.clicked.connect(lambda: self.add_row(edit=True))
        actions.addWidget(self.add_button)
        self.remove_button = button(t("Supprimer"), "remove")
        self.remove_button.clicked.connect(self.remove_rows)
        actions.addWidget(self.remove_button)
        self.undo = button("", "undo")
        self.undo.setFixedWidth(40)
        self.undo.setAccessibleName(t("Annuler la suppression"))
        self.undo.setToolTip(self.undo.accessibleName())
        self.undo.clicked.connect(self.undo_removal)
        self.undo.hide()
        actions.addWidget(self.undo)
        actions.addStretch()
        self.pending = label(t("Modifications en attente"), "Hint")
        self.pending.hide()
        actions.addWidget(self.pending)
        self.cancel_close = button(t("Continuer à modifier"), "edit")
        self.discard = button(t("Écarter les modifications"), "remove")
        self.cancel_close.clicked.connect(lambda: self._confirm_close(False))
        self.discard.clicked.connect(lambda: super(VocabularyDialog, self).reject())
        for control in (self.cancel_close, self.discard):
            control.hide()
            actions.addWidget(control)
        self.save_button = button(t("Enregistrer"), "save", "Save")
        self.save_button.clicked.connect(self.save_entries)
        actions.addWidget(self.save_button)
        layout.addLayout(actions)

    def reject(self):
        self.close_button.setFocus()
        rows = self._entries()
        incomplete = any(e["aliases"] and not key(e["name"]) for e in rows)
        if self.discard.isHidden() and (incomplete or normalize_vocabulary(rows) != self.entries):
            self._confirm_close(True)
        elif not self.discard.isHidden():
            self._confirm_close(False)
        else:
            super().reject()

    def _confirm_close(self, confirm):
        for control in (self.cancel_close, self.discard):
            control.setVisible(confirm)
        for control in (self.add_button, self.remove_button):
            control.setVisible(not confirm)
        self.undo.setVisible(not confirm and bool(self._deleted))
        self.pending.setVisible(not confirm)
        if confirm:
            self.cancel_close.setFocus()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        for i, grip in enumerate(self.grips):
            grip.move(self.width() - 15 if i % 2 else 0, self.height() - 15 if i // 2 else 0)
            grip.raise_()
        self.pending.setMaximumWidth(0 if self.width() < 760 else 250)
        self.count.setVisible(self.width() >= 740)
        self.test_title.setVisible(self.width() >= 815)
        compact = self.height() < 685
        self.panel.layout().setSpacing(4 if compact else 7)
        self.panel.layout().setContentsMargins(
            12 if compact else 16, 8 if compact else 12, 12 if compact else 16, 8
        )
        self.surface_layout.setSpacing(7 if compact else 11)
        self.surface_layout.setContentsMargins(
            18 if compact else 24, 13 if compact else 17, 18 if compact else 24, 13 if compact else 19
        )

    def _clicked(self, index):
        if index.column() == 2:
            self.table.edit(index)
            editor = self.table.focusWidget()
            if isinstance(editor, CategoryChoice):
                editor.showPopup()
        elif index.column() == 1:
            self.aliases.setFocus()

    def add_row(
        self,
        name="",
        aliases="",
        category=None,
        *,
        first=True,
        edit=False,
        modes=(),
        excluded=(),
        position=None,
    ):
        if edit:
            self.search.clear()
        if category is None:
            category = self.active_category or "proper_name"
        row = position if position is not None else (0 if first else self.table.rowCount())
        with QSignalBlocker(self.table):
            self.table.insertRow(row)
            word = QTableWidgetItem(name)
            font = self.table.font()
            font.setWeight(font.Weight.DemiBold)
            word.setFont(font)
            self.table.setItem(row, 0, word)
            if isinstance(aliases, str):
                aliases = split_aliases(aliases)
            errors = QTableWidgetItem(", ".join(aliases))
            errors.setData(Qt.UserRole + 3, aliases)
            errors.setData(Qt.UserRole, list(modes))
            errors.setData(Qt.UserRole + 1, list(excluded))
            errors.setFlags(errors.flags() & ~Qt.ItemIsEditable)
            errors.setForeground(QColor("#e6d2bf"))
            self.table.setItem(row, 1, errors)
            item = QTableWidgetItem(self.t(CATEGORY_LABELS.get(category, "À classer")))
            if category:
                item.setIcon(category_icon(category))
            item.setData(Qt.UserRole, category)
            item.setForeground(QColor("#ffce88"))
            item.setToolTip(self.t("Cliquez pour choisir une catégorie."))
            self.table.setItem(row, 2, item)
        if not self._loading:
            self.set_filter(self.active_category, row)
            self._changed()
            if edit:
                self.table.scrollToItem(word)
                self.table.setFocus()
                self.table.editItem(word)

    def _entry(self, row):
        errors = self.table.item(row, 1)
        aliases = errors.data(Qt.UserRole + 3)
        return dict(
            name=self.table.item(row, 0).text().strip(),
            aliases=aliases if aliases is not None else split_aliases(errors.text()),
            category=self.table.item(row, 2).data(Qt.UserRole),
            variants=errors.data(Qt.UserRole) or [],
            excluded=errors.data(Qt.UserRole + 1) or [],
        )

    def _entries(self):
        return [self._entry(i) for i in range(self.table.rowCount())]

    def set_filter(self, identity, preferred=None):
        self.active_category = identity
        self.tabs[identity].setChecked(True)
        search = key(self.search.text())
        visible = []
        with QSignalBlocker(self.table):
            for i in range(self.table.rowCount()):
                match = not identity or self.table.item(i, 2).data(Qt.UserRole) == identity
                if match and search:
                    match = any(search in key(self.table.item(i, col).text()) for col in (0, 1))
                self.table.setRowHidden(i, not match)
                if match:
                    visible.append(i)
            if preferred is None:
                preferred = self.table.currentRow()
            row = preferred if preferred in visible else next(iter(visible), -1)
            self.table.clearSelection()
            self.table.setCurrentCell(row, 0)
            if row >= 0:
                self.table.selectRow(row)
        self._count()
        self._show_entry()

    def _count(self):
        total = sum(
            bool(self.table.item(i, 0).text().strip()) and not self.table.isRowHidden(i)
            for i in range(self.table.rowCount())
        )
        self.count.setText(f"{total} {self.t('mot' if total == 1 else 'mots')}")

    def _show_entry(self):
        if self._loading:
            return
        row = self.table.currentRow()
        self.scroll.verticalScrollBar().setValue(0)
        self.panel.setEnabled(row >= 0)
        self.remove_button.setEnabled(row >= 0)
        self._loading = True
        self.show_filter.setChecked(False)
        entry = self._entry(row) if row >= 0 else {}
        self.name.setText(entry.get("name", ""))
        self.aliases.setPlainText("\n".join(entry.get("aliases", [])))
        modes = entry.get("variants", ())
        self.auto.setChecked(bool(modes))
        for mode, option in self.modes.items():
            option.setChecked(mode in modes)
            option.setEnabled(bool(modes))
        self._loading = False
        self._show_forms()

    def _toggle_auto(self, enabled):
        if self._loading:
            return
        remembered = self.table.item(self.table.currentRow(), 1)
        if not enabled:
            with QSignalBlocker(self.table):
                remembered.setData(Qt.UserRole + 2, remembered.data(Qt.UserRole))
        modes = remembered.data(Qt.UserRole + 2) or ["spacing", "double", "sounds"]
        for mode, option in self.modes.items():
            with QSignalBlocker(option):
                option.setEnabled(enabled)
                option.setChecked(enabled and mode in modes)
        self._write_entry()

    def _write_entry(self):
        row = self.table.currentRow()
        if self._loading or row < 0:
            return
        with QSignalBlocker(self.table):
            self.table.item(row, 0).setText(self.name.text())
            errors = self.table.item(row, 1)
            if self.sender() is self.aliases:
                aliases = split_aliases(self.aliases.toPlainText())
                errors.setText(", ".join(aliases))
                errors.setData(Qt.UserRole + 3, aliases)
            modes = [m for m, option in self.modes.items() if option.isChecked()]
            errors.setData(Qt.UserRole, modes)
        self._changed()

    def _item_changed(self, item):
        if self._loading:
            return
        self._changed()
        if item.column() == 1:
            with QSignalBlocker(self.table):
                item.setData(Qt.UserRole + 3, split_aliases(item.text()))
        if item.column() == 2:
            self.set_filter(self.active_category)
        elif item.row() == self.table.currentRow():
            self._show_entry()

    def _changed(self):
        if not self.discard.isHidden():
            self._confirm_close(False)
        self.pending.show()
        self.notice.hide()
        self._processor = None
        if self.table.rowCount() == 1:
            self.table.viewport().update()
        self.preview_result.clear()
        self.preview_result.setToolTip("")
        self._timer.start(130)

    def refresh_preview(self):
        self._timer.stop()
        self._count()
        self._processor = TextPostprocessor.from_settings(self.preferences, self._entries())
        self._test_sample()
        self._show_forms()

    def _test_sample(self):
        if self._processor is None:
            return
        formatted = TextFormatter(self.preferences).format(self.sample.text())
        value = self._processor.apply(formatted, self.preferences.language)
        self.preview_result.setText(value)
        self.preview_result.setCursorPosition(0)
        self.preview_result.setToolTip(f"<qt>{html.escape(value)}</qt>")

    def _show_forms(self):
        scroll = self.forms.verticalScrollBar().value()
        current = self.forms.currentItem()
        selected = current.text() if current else None
        self.forms.clear()
        self.hint.clear()
        self.hint.setToolTip("")
        self.show_filter.setVisible(self.auto.isChecked())
        if not self.auto.isChecked():
            self.show_filter.setChecked(False)
        self.forms.setVisible(self.auto.isChecked())
        self.hint.setWordWrap(not self.auto.isChecked())
        row = self.table.currentRow()
        if row < 0 or self._processor is None:
            return
        t = self.t
        entry = self._entry(row)
        if not self.auto.isChecked():
            self.hint.setText(
                t("Activez cette option pour proposer des variantes à partir du mot et de ses erreurs.")
            )
            return
        if not entry["variants"]:
            self.hint.setText(t("Choisissez au moins une option."))
            return
        vocabulary = self._processor.vocabulary
        blocked = set(entry["excluded"])
        forms = automatic_variants(entry) - vocabulary.explicit
        conflicts = forms & vocabulary.generated_conflicts
        available = forms - conflicts
        active = available - blocked
        for value in sorted(available, key=lambda x: (len(x), x)):
            item = QListWidgetItem(value)
            item.setToolTip(t("Cliquez pour exclure ou rétablir une forme."))
            self.forms.addItem(item)
            if value == selected:
                self.forms.setCurrentItem(item)
            if value in blocked:
                item.setData(Qt.UserRole, True)
                font = item.font()
                font.setStrikeOut(True)
                item.setFont(font)
                item.setForeground(QColor("#bdac99"))
        self._filter_forms()
        if selected:
            self.forms.doItemsLayout()
            self.forms.verticalScrollBar().setValue(scroll)
        if conflicts:
            self.hint.setText(f"{t('Formes ambiguës ignorées')} · {len(conflicts)}")
            self.hint.setToolTip(", ".join(sorted(conflicts)))
        elif not forms:
            self.hint.setText(t("Aucune variante pour ces réglages."))
        else:
            self.hint.setText(
                f"{len(active)}/{len(available)}   ·   {t('Cliquez pour exclure ou rétablir.')}"
            )

    def _toggle_form(self, item):
        errors = self.table.item(self.table.currentRow(), 1)
        excluded = set(errors.data(Qt.UserRole + 1) or [])
        excluded.symmetric_difference_update({item.text()})
        with QSignalBlocker(self.table):
            errors.setData(Qt.UserRole + 1, sorted(excluded))
        self._changed()
        self._timer.start(0)

    def eventFilter(self, source, event):
        if (
            source is self.forms
            and event.type() == QEvent.KeyPress
            and event.key() in (Qt.Key_Space, Qt.Key_Enter, Qt.Key_Return)
        ):
            if self.forms.currentItem():
                self._toggle_form(self.forms.currentItem())
            return True
        return super().eventFilter(source, event)

    def _search_forms(self, show):
        self.filter_forms.setVisible(show)
        if show:
            self.filter_forms.setFocus()
        else:
            self.filter_forms.clear()

    def _filter_forms(self):
        query = key(self.filter_forms.text())
        for i in range(self.forms.count()):
            item = self.forms.item(i)
            item.setHidden(bool(query and query not in item.text()))

    def remove_rows(self):
        rows = sorted(
            index.row()
            for index in self.table.selectionModel().selectedRows()
            if not self.table.isRowHidden(index.row())
        )
        if not rows:
            return
        self._deleted.append([(row, self._entry(row)) for row in rows])
        with QSignalBlocker(self.table):
            for row in reversed(rows):
                self.table.removeRow(row)
        self.undo.show()
        self._changed()
        self.set_filter(self.active_category, min(rows[0], self.table.rowCount() - 1))

    def undo_removal(self):
        if not self._deleted:
            return
        removed = self._deleted.pop()
        self._loading = True
        for row, entry in removed:
            self.add_row(
                entry["name"],
                entry["aliases"],
                entry["category"],
                position=row,
                modes=entry["variants"],
                excluded=entry["excluded"],
            )
        self._loading = False
        self.undo.setVisible(bool(self._deleted))
        self._changed()
        self.search.clear()
        self.set_filter("", removed[0][0])

    def _warning(self, message, row=None):
        if row is not None:
            self.search.clear()
            self.set_filter("", row)
            self.table.scrollToItem(self.table.item(row, 0))
            self.name.setFocus()
        self.notice.setText(message)
        self.notice.show()

    def save_entries(self):
        self.save_button.setFocus()
        rows = self._entries()
        for i, entry in enumerate(rows):
            if not key(entry["name"]) and (entry["name"] or entry["aliases"]):
                self._warning(self.t("Indiquez le mot ou nom correct pour cette ligne."), i)
                return
        # A save can arrive before the debounce timer, including via Ctrl+S.
        self._timer.stop()
        self._processor = TextPostprocessor.from_settings(self.preferences, rows)
        self._test_sample()
        vocabulary = self._processor.vocabulary
        if vocabulary.conflicts:
            self._show_forms()
            term = min(vocabulary.conflicts)
            names = vocabulary.conflicts[term]
            row = next(i for i, e in enumerate(rows) if e["name"] in names)
            self._warning(
                f"{self.t('Une même forme désigne plusieurs mots')} · « {term} » → " + ", ".join(names), row
            )
            return
        if self.save_callback is not None and not self.save_callback(vocabulary.entries):
            self._show_forms()
            self._warning(self.t("Enregistrement impossible. Vos modifications restent ici ; réessayez."))
            return
        self.entries = vocabulary.entries
        self.accept()
