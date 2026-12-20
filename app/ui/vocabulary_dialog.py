from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QColor, QPen, QPainter, QIcon, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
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

from app.core.text_options import CATEGORY_LABELS, VOCABULARY_CATEGORIES, Vocabulary, normalize_vocabulary
from app.ui.caption_button import CaptionButton
from app.ui.preferences import ChoiceBox
from app.ui.premium import Chrome, label
from app.ui.interface import Library, translator


def category_icon(identity):
    paths = {
        "": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
        "proper_name": "M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M4 21v-2a8 6 0 0 1 16 0v2",
        "city": "M12 22S4 14 4 9a8 8 0 0 1 16 0c0 5-8 13-8 13z M15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
        "product": "M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10 M8 5l8 5",
        "technical": "M7 6l-5 6 5 6 M17 6l5 6-5 6 M14 3l-4 18",
    }
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{paths[identity]}" fill="none" stroke="#efbc76" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    pix = QPixmap(48,48)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    return QIcon(pix)


class CategoryChoice(ChoiceBox):
    def __init__(self,parent):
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
        popup.setWindowFlag(Qt.NoDropShadowWindowHint,True)

    def showPopup(self):
        super().showPopup()
        popup = self.view().window()
        bounds = self.window().frameGeometry().intersected(self.screen().availableGeometry()).adjusted(8,8,-8,-8)
        below = self.mapToGlobal(QPoint(0,self.height()+2))
        top = self.mapToGlobal(QPoint(0,-2)).y()
        available = max(bounds.bottom()-below.y(),top-bounds.top())
        height = min(available, self.view().sizeHintForRow(0)*self.count()+14)
        y = below.y() if below.y()+height <= bounds.bottom() else top-height
        width = min(bounds.width(), max(178,self.width()))
        popup.setGeometry(max(bounds.left(),min(below.x(),bounds.right()-width)),y,width,height)



class CategoryDelegate(QStyledItemDelegate):
    """Create the category selector only while editing a cell, even for large dictionaries."""

    def createEditor(self, parent, option, index):
        t = self.parent().window().t
        editor = CategoryChoice(parent)
        editor.setAccessibleName("Catégorie du mot")
        editor.addItem(t("À classer"), "")
        for identity, name in VOCABULARY_CATEGORIES:
            editor.addItem(t(name), identity)
        editor.activated.connect(lambda: self.commitData.emit(editor))
        return editor

    def setEditorData(self, editor, index):
        editor.setCurrentIndex(max(0, editor.findData(index.data(Qt.UserRole) or "")))

    def setModelData(self, editor, model, index):
        identity = editor.currentData()
        model.setData(index, editor.currentText(), Qt.EditRole)
        model.setData(index, identity, Qt.UserRole)

    def paint(self, painter, option, index):
        super().paint(painter, option, index)
        painter.save()
        painter.setPen(QPen(QColor("#bd8c5f"), 1.2, Qt.SolidLine, Qt.RoundCap))
        x, y = option.rect.right() - 13, option.rect.center().y()
        painter.drawLine(x - 3, y - 1, x, y + 2)
        painter.drawLine(x, y + 2, x + 3, y - 1)
        painter.restore()


class VocabularyDialog(QDialog):
    def __init__(self, entries, parent=None, save_callback=None):
        super().__init__(parent, Qt.FramelessWindowHint)
        self.t = t = translator(getattr(getattr(parent, "preferences", None), "ui_language", "fr"))
        self.setWindowTitle(t("Dictionnaire") + " — Voxcalibur")
        self.setAttribute(Qt.WA_TranslucentBackground)
        area = self.screen().availableGeometry()
        self.setMinimumSize(720, 400)
        self.resize(min(860, area.width() - 40), min(540, area.height() - 40))
        self.entries = normalize_vocabulary(entries)
        self.save_callback = save_callback
        self.active_category = ""
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        shell = Library(dictionary=True)
        shell.setStyleSheet("""
            QLabel#PageTitle {font:24px Georgia;color:#fff1d7}
            QPushButton#CategoryFilter {background:transparent;color:#e5d5c2;border:none;border-radius:0;
                padding:8px 10px;border-bottom:2px solid transparent;font:600 13px 'Segoe UI'}
            QPushButton#CategoryFilter:checked {color:#ffd698;border-bottom:2px solid #edaa4d}
            QPushButton#CategoryFilter:hover,QPushButton#CategoryFilter:focus {background:rgba(253,183,94,22);color:white}
            QLabel#DictionaryHint {background:transparent;border:none;color:#f6dfbd;padding:2px;font:13px 'Segoe UI'}
            QPushButton#Action,QPushButton#Primary {background:#241c16;border:1px solid #785939;
                border-radius:7px;padding:0 18px;font:600 13px 'Segoe UI';color:#ffebcf}
            QPushButton#Primary {background:#eeb76b;color:#221407;border-color:#ffcf88}
            QPushButton#Action:hover,QPushButton#Action:focus {background:#46301d;border-color:#edb76c}
            QPushButton#Primary:hover,QPushButton#Primary:focus {background:#ffcf8c}
        """)
        outer.addWidget(shell)
        layout = QVBoxLayout(shell)
        layout.setContentsMargins(24, 18, 24, 22)
        layout.setSpacing(12)
        chrome = Chrome()
        title = QHBoxLayout(chrome)
        title.setContentsMargins(0, 0, 0, 0)
        heading = label(self.t("Dictionnaire"), "PageTitle")
        heading.setAttribute(Qt.WA_TransparentForMouseEvents)
        title.addWidget(heading)
        title.addStretch()
        close = self.close_button = CaptionButton(close=True)
        close.setAccessibleName(self.t("Fermer le dictionnaire"))
        close.setToolTip(close.accessibleName())
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)
        title.addWidget(close)
        layout.addWidget(chrome)
        filters = QHBoxLayout()
        filters.setSpacing(3)
        self.filter_group = QButtonGroup(self)
        self.filter_buttons = {}
        for identity, name in (("", "Tous"), *VOCABULARY_CATEGORIES):
            button = QPushButton(t(name))
            button.setObjectName("CategoryFilter")
            button.setIcon(category_icon(identity))
            button.setIconSize(QSize(16,16))
            button.setCursor(Qt.PointingHandCursor)
            button.setAutoDefault(False)
            button.setCheckable(True)
            button.setChecked(not identity)
            button.clicked.connect(lambda checked, category=identity: self.set_filter(category))
            self.filter_group.addButton(button)
            self.filter_buttons[identity] = button
            filters.addWidget(button)
        filters.addStretch()
        layout.addLayout(filters)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            [t("Mot ou nom correct"), t("Erreurs habituelles"), t("Catégorie")]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.setColumnWidth(2, 168)
        self.table.horizontalHeaderItem(1).setToolTip(t("Séparez les variantes par des virgules."))
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(
            """
            QTableWidget {background:rgba(22,17,13,232);alternate-background-color:#2c231c;color:#fff7eb;
                selection-color:white;selection-background-color:#533b23;border:1px solid #58422c;
                border-radius:8px;outline:0;font:14px 'Segoe UI'}
            QHeaderView::section {background:#30251b;color:#f5d4a0;border:0;border-bottom:1px solid #876442;
                font:600 13px 'Segoe UI';padding:11px}
            QTableWidget::item {padding-left:10px;border-bottom:1px solid #745637}
            QTableWidget::item:selected {color:white;background:#543d27}
            QLineEdit {background:#2b2118;color:white;border:1px solid #bd935c;padding:4px}
            """
        )
        self.table.viewport().setAutoFillBackground(False)
        self.table.setItemDelegateForColumn(2, CategoryDelegate(self.table))
        self.table.clicked.connect(self.edit_category)
        for entry in self.entries:
            self.add_row(entry["name"], ", ".join(entry["aliases"]), entry.get("category", ""), first=False)
        if not self.entries:
            self.add_row()
        self.table.itemChanged.connect(self.apply_filter)
        layout.addWidget(self.table, 1)
        layout.addWidget(
            label(
                "Pouzauge, Pousauges → Pouzauges.  " + t("Séparez les variantes par des virgules."),
                "DictionaryHint",
            )
        )
        self.notice = label("", "Notice")
        self.notice.hide()
        layout.addWidget(self.notice)
        actions = QHBoxLayout()
        self.add_button = QPushButton(self.t("Ajouter un mot"))
        self.add_button.clicked.connect(lambda: self.add_row(edit=True))
        actions.addWidget(self.add_button)
        remove = QPushButton(self.t("Supprimer"))
        remove.clicked.connect(self.remove_rows)
        actions.addWidget(remove)
        actions.addStretch()
        save = QPushButton(self.t("Enregistrer"))
        for action in (self.add_button, remove, save):
            action.setObjectName("Action")
            action.setFixedSize(144,38)
            action.setAutoDefault(False)
            action.setCursor(Qt.PointingHandCursor)
        save.setObjectName("Primary")
        save.clicked.connect(self.save_entries)
        actions.addWidget(save)
        layout.addLayout(actions)

    def add_row(self, name="", aliases="", category=None, *, first=True, edit=False):
        if category is None:
            category = self.active_category or "proper_name"
        row = 0 if first else self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(name))
        self.table.setItem(row, 1, QTableWidgetItem(aliases))
        category_item = QTableWidgetItem(self.t(CATEGORY_LABELS.get(category, "À classer")))
        category_item.setData(Qt.UserRole, category)
        category_item.setForeground(QColor("#ffdb9d"))
        category_item.setToolTip(self.t("Cliquez pour choisir une catégorie."))
        self.table.setItem(row, 2, category_item)
        if first or self.active_category:
            self.apply_filter()
        if edit:
            self.table.clearSelection()
            self.table.setCurrentCell(row, 0)
            self.table.scrollToItem(self.table.item(row, 0), QAbstractItemView.PositionAtTop)
            self.table.editItem(self.table.item(row, 0))

    def edit_category(self, index):
        if index.column() == 2:
            self.table.edit(index)

    def set_filter(self, category):
        self.active_category = category
        self.filter_buttons[category].setChecked(True)
        self.table.clearSelection()
        self.apply_filter()

    def apply_filter(self, *_):
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 2)
            category = item.data(Qt.UserRole) if item else ""
            self.table.setRowHidden(row, bool(self.active_category and category != self.active_category))

    def remove_rows(self):
        for row in sorted({item.row() for item in self.table.selectedIndexes()}, reverse=True):
            self.table.removeRow(row)

    def save_entries(self):
        entries = []
        for row in range(self.table.rowCount()):
            name = self.table.item(row, 0).text().strip()
            aliases = self.table.item(row, 1).text().strip()
            if aliases and not name:
                self.notice.setText(self.t("Indiquez le mot ou nom correct pour cette ligne."))
                self.notice.show()
                return
            if name:
                entry = {
                    "name": name,
                    "aliases": [part.strip() for part in aliases.split(",") if part.strip()],
                    "category": self.table.item(row, 2).data(Qt.UserRole),
                }
                entries.append(entry)
        entries = normalize_vocabulary(entries)
        if Vocabulary(entries).ambiguous:
            self.notice.setText(
                self.t("Une même erreur correspond à plusieurs mots. Modifiez les lignes concernées.")
            )
            self.notice.show()
            return
        if self.save_callback is not None and not self.save_callback(entries):
            self.notice.setText(
                self.t("Enregistrement impossible. Vos modifications restent ici ; réessayez.")
            )
            self.notice.show()
            return
        self.entries = entries
        self.accept()
