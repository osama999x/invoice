from PySide6.QtCore import QAbstractTableModel, QModelIndex, QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableView,
    QVBoxLayout,
)

from database import list_invoices
from i18n import tr
from ui.formatters import format_date, format_money
from ui.icons import muted_icon, white_icon
from ui.theme import BLUE, MUTED, RED, SUCCESS, TEXT, WARNING

COLUMNS = (
    ("invoice_date", "col.date", format_date, Qt.AlignLeft),
    ("name", "col.supplier", None, Qt.AlignLeft),
    ("invoice_id", "col.invoice", None, Qt.AlignLeft),
    ("total_incl_vat", "col.total", format_money, Qt.AlignRight),
    ("status", "col.status", None, Qt.AlignCenter),
)

BADGES = {
    "processed": ("status.processed", QColor("#E8F7EF"), QColor(SUCCESS)),
    "pending": ("status.pending", QColor("#EEF2FF"), QColor(BLUE)),
    "unknown_supplier": ("status.unknown_supplier", QColor("#FDECEC"), QColor(RED)),
    "others": ("status.others", QColor("#F3F4F6"), QColor(MUTED)),
    "duplicate": ("status.duplicate", QColor("#FFF7ED"), QColor(WARNING)),
    "error": ("status.error", QColor("#FDECEC"), QColor(RED)),
}

FILTERS = (
    ("filter.all", ""),
    ("filter.processed", "processed"),
    ("filter.unknown", "unknown_supplier"),
    ("filter.others", "others"),
    ("filter.duplicates", "duplicate"),
)

PATH_ROLE = Qt.UserRole + 1
ROW_ROLE = Qt.UserRole + 2


def _same_row(old, new):
    return (
        old.get("id") == new.get("id")
        and old.get("status") == new.get("status")
        and old.get("final_path") == new.get("final_path")
        and old.get("invoice_id") == new.get("invoice_id")
        and old.get("name") == new.get("name")
        and old.get("total_incl_vat") == new.get("total_incl_vat")
    )


class InvoiceModel(QAbstractTableModel):
    def __init__(self):
        super().__init__()
        self._rows = []

    def set_rows(self, rows):
        incoming = list(rows)
        if len(incoming) == len(self._rows) and all(
            _same_row(old, new) for old, new in zip(self._rows, incoming)
        ):
            return False
        previous = {row.get("id") for row in self._rows}
        added = bool(previous) and any(row.get("id") not in previous for row in incoming)
        self.beginResetModel()
        self._rows = incoming
        self.endResetModel()
        return added

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(COLUMNS)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        row = self._rows[index.row()]
        key, _title, formatter, alignment = COLUMNS[index.column()]
        if role == PATH_ROLE:
            return row.get("final_path") or row.get("source_path")
        if role == ROW_ROLE:
            return row
        if role == Qt.DisplayRole:
            value = row[key]
            if key == "name" and row.get("status") == "unknown_supplier":
                tax = row.get("pending_tax_id") or row.get("tax_id") or "?"
                return tr("row.pending", tax=tax)
            if key == "status" or formatter is None:
                return "" if value is None else str(value)
            if key == "invoice_date" and not value:
                return "—"
            if key == "total_incl_vat" and row.get("status") == "others":
                return "—"
            return formatter(value)
        if role == Qt.TextAlignmentRole:
            return alignment | Qt.AlignVCenter
        if role == Qt.ForegroundRole:
            return QColor(TEXT)
        if role == Qt.ToolTipRole:
            if key == "status":
                label_key = BADGES.get(row.get("status"), (None,))[0]
                return tr(label_key) if label_key else None
            shown = self.data(index, Qt.DisplayRole)
            return shown or None
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation != Qt.Horizontal or not 0 <= section < len(COLUMNS):
            return None
        _key, title, _formatter, alignment = COLUMNS[section]
        if role == Qt.DisplayRole:
            return tr(title)
        if role == Qt.TextAlignmentRole:
            return alignment | Qt.AlignVCenter
        return None

    def row_data(self, row):
        if not 0 <= row < len(self._rows):
            return None
        return self._rows[row]

    def final_path(self, row):
        data = self.row_data(row)
        if not data:
            return None
        return data.get("final_path") or data.get("source_path")


class StatusDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        status = opt.text
        opt.text = ""
        widget = option.widget
        style = widget.style() if widget else QApplication.style()
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, widget)
        if not status:
            return

        label_key, bg, fg = BADGES.get(
            status,
            (None, QColor("#F3F4F6"), QColor(MUTED)),
        )
        text = tr(label_key) if label_key else status.replace("_", " ").title()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        font = painter.font()
        font.setBold(True)
        font.setPointSize(max(font.pointSize(), 10))
        painter.setFont(font)
        text_width = painter.fontMetrics().horizontalAdvance(text)
        pill = QRect(0, 0, text_width + 24, 26)
        pill.moveCenter(option.rect.center())
        painter.setPen(Qt.NoPen)
        painter.setBrush(bg)
        painter.drawRoundedRect(pill, 13, 13)
        painter.setPen(fg)
        painter.drawText(pill, Qt.AlignCenter, text)
        painter.restore()


class InvoiceView(QTableView):
    def __init__(self):
        super().__init__()
        self.placeholder = QLabel("", self.viewport())
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet(f"color: {MUTED}; background: transparent;")
        self.placeholder.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.placeholder.hide()

    def set_placeholder(self, text):
        self.placeholder.setText(text)
        self.placeholder.setVisible(bool(text))
        self._place_placeholder()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place_placeholder()

    def _place_placeholder(self):
        self.placeholder.setGeometry(self.viewport().rect())


class InvoiceTable(QFrame):
    open_requested = Signal(str)
    register_supplier_requested = Signal(dict)
    suppliers_requested = Signal()
    export_requested = Signal()
    preview_requested = Signal(str)
    details_requested = Signal(dict)

    def __init__(self):
        super().__init__()
        self.setObjectName("panel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.model = InvoiceModel()
        self.view = InvoiceView()
        self.view.setModel(self.model)
        self.view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.view.setShowGrid(False)
        self.view.setAlternatingRowColors(True)
        self.view.setWordWrap(False)
        self.view.setFocusPolicy(Qt.NoFocus)
        self.view.setMouseTracking(True)
        self.view.viewport().setAttribute(Qt.WA_Hover, True)
        self.view.setCursor(Qt.PointingHandCursor)
        self.view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.view.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.view.verticalScrollBar().setSingleStep(16)
        self.view.verticalHeader().setVisible(False)
        self.view.verticalHeader().setDefaultSectionSize(46)
        self.view.setItemDelegateForColumn(4, StatusDelegate(self.view))
        self._detail_timer = QTimer(self)
        self._detail_timer.setSingleShot(True)
        self._detail_timer.setInterval(240)
        self._detail_timer.timeout.connect(self._emit_details)
        self._armed_row = None
        self._suppress_details = False
        self.view.clicked.connect(self._arm_details)
        self.view.activated.connect(self._activate_row)
        header = self.view.horizontalHeader()
        header.setFixedHeight(46)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Fixed)
        self.view.setColumnWidth(4, 210)

        self.heading = QLabel(tr("table.title"))
        self.heading.setObjectName("panelTitle")
        self.heading.setToolTip(tr("table.hint"))

        self.search = QLineEdit()
        self.search.setObjectName("searchBox")
        self.search.setPlaceholderText(tr("table.search"))
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumWidth(120)
        self.search.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.search.addAction(muted_icon("search"), QLineEdit.LeadingPosition)
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(160)
        self._search_timer.timeout.connect(self.reload)
        self.search.textChanged.connect(self._search_timer.start)

        self.status_filter = QComboBox()
        self.status_filter.setMinimumWidth(150)
        self._fill_filters()
        self.status_filter.currentIndexChanged.connect(self.reload)

        self.suppliers_btn = QPushButton(" " + tr("nav.suppliers"))
        self.suppliers_btn.setCursor(Qt.PointingHandCursor)
        self.suppliers_btn.setProperty("primary", True)
        self.suppliers_btn.setIcon(white_icon("users"))
        self.suppliers_btn.clicked.connect(self.suppliers_requested.emit)

        self.export_btn = QPushButton(" " + tr("nav.export"))
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.setIcon(muted_icon("download"))
        self.export_btn.clicked.connect(self.export_requested.emit)

        title_row = QHBoxLayout()
        title_row.setSpacing(10)
        title_row.setAlignment(Qt.AlignVCenter)
        title_row.addWidget(self.heading, 0, Qt.AlignVCenter)
        title_row.addStretch(1)
        title_row.addWidget(self.search, 0, Qt.AlignVCenter)
        title_row.addWidget(self.status_filter, 0, Qt.AlignVCenter)
        title_row.addWidget(self.suppliers_btn, 0, Qt.AlignVCenter)
        title_row.addWidget(self.export_btn, 0, Qt.AlignVCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        layout.addLayout(title_row)
        layout.addWidget(self.view, 1)

    def _fill_filters(self, current=""):
        self.status_filter.blockSignals(True)
        self.status_filter.clear()
        for key, value in FILTERS:
            self.status_filter.addItem(tr(key), value)
        index = self.status_filter.findData(current)
        self.status_filter.setCurrentIndex(index if index >= 0 else 0)
        self.status_filter.blockSignals(False)

    def retranslate(self):
        self.heading.setText(tr("table.title"))
        self.heading.setToolTip(tr("table.hint"))
        self.search.setPlaceholderText(tr("table.search"))
        self.suppliers_btn.setText(" " + tr("nav.suppliers"))
        self.export_btn.setText(" " + tr("nav.export"))
        self._fill_filters(self.status_filter.currentData())
        if self.model.columnCount():
            self.model.headerDataChanged.emit(Qt.Horizontal, 0, self.model.columnCount() - 1)
        self.view.viewport().update()
        self.reload()

    def reload(self):
        rows = list_invoices(self.search.text(), status=self.status_filter.currentData() or "")
        self.model.set_rows(rows)
        if rows:
            self.view.set_placeholder("")
            return
        if self.search.text().strip() or self.status_filter.currentData():
            message = tr("table.empty.filters")
        else:
            message = tr("table.empty.none")
        self.view.set_placeholder(message)

    def _arm_details(self, index):
        if self._suppress_details:
            return
        row = self.model.row_data(index.row())
        if not row:
            return
        self.preview_requested.emit(self.model.final_path(index.row()) or "")
        self._armed_row = row
        self._detail_timer.start()

    def _emit_details(self):
        if self._armed_row:
            self.details_requested.emit(self._armed_row)

    def _clear_suppress(self):
        self._suppress_details = False

    def _activate_row(self, index):
        self._detail_timer.stop()
        self._suppress_details = True
        QTimer.singleShot(500, self._clear_suppress)
        row = self.model.row_data(index.row())
        if not row:
            return
        if row.get("status") == "unknown_supplier":
            self.register_supplier_requested.emit(row)
            return
        stored = self.model.final_path(index.row()) or ""
        self.open_requested.emit(stored)
