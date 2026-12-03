"""Full-page supplier list, matching the Settings page layout."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database import find_supplier, list_suppliers, upsert_supplier
from file_service import safe_filename
from i18n import tr
from ui.icons import muted_icon, white_icon
from ui.motion import schedule_fit
from ui.widgets import restyle


class SuppliersPage(QWidget):
    notice = Signal(str, str)
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("root")
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self._rows = []

        self.title = QLabel(tr("dialog.suppliers.heading"))
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.title.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.subtitle = QLabel(tr("dialog.suppliers.subtitle"))
        self.subtitle.setObjectName("pageSubtitle")
        self.subtitle.setWordWrap(True)
        self.subtitle.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.subtitle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        self.count_label = QLabel()
        self.count_label.setObjectName("panelHint")
        self.count_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.count_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.search = QLineEdit()
        self.search.setObjectName("searchBox")
        self.search.setPlaceholderText(tr("dialog.suppliers.search"))
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumWidth(0)
        self.search.addAction(muted_icon("search"), QLineEdit.LeadingPosition)
        self.search.textChanged.connect(self._apply_filter)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            [tr("dialog.suppliers.nif"), tr("dialog.suppliers.name"), tr("dialog.suppliers.folder")]
        )
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.table.setMinimumHeight(0)
        self.table.cellClicked.connect(self._fill_from_row)

        self.empty = QLabel(tr("dialog.suppliers.empty"))
        self.empty.setObjectName("emptyBody")
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.setWordWrap(True)
        self.empty.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.empty.hide()

        self.tax_edit = QLineEdit()
        self.tax_edit.setPlaceholderText(tr("dialog.suppliers.nif_ph"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(tr("dialog.suppliers.name_ph"))
        self.folder_edit = QLineEdit()
        self.folder_edit.setPlaceholderText(tr("dialog.suppliers.folder_ph"))
        for field in (self.tax_edit, self.name_edit, self.folder_edit):
            field.setMinimumWidth(0)
            field.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            field.textChanged.connect(self._clear_form_error)
        self.form_error = QLabel("")
        self.form_error.setObjectName("fieldError")
        self.form_error.setWordWrap(True)
        self.form_error.hide()

        self.save_btn = QPushButton(" " + tr("dialog.suppliers.save"))
        self.save_btn.setProperty("primary", True)
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setIcon(white_icon("check"))
        self.save_btn.clicked.connect(self._save)

        form = QHBoxLayout()
        form.setSpacing(8)
        form.addWidget(self.tax_edit, 1)
        form.addWidget(self.name_edit, 2)
        form.addWidget(self.folder_edit, 1)
        form.addWidget(self.save_btn)

        card = QFrame()
        card.setObjectName("panel")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setMinimumWidth(0)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(12)
        card_layout.addWidget(self.search)
        card_layout.addLayout(form)
        card_layout.addWidget(self.form_error)
        card_layout.addWidget(self.count_label)
        card_layout.addWidget(self.table)
        card_layout.addWidget(self.empty)

        column = QWidget()
        column.setMinimumWidth(0)
        column.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        column_layout = QVBoxLayout(column)
        column_layout.setContentsMargins(0, 0, 0, 0)
        column_layout.setSpacing(16)
        column_layout.addWidget(self.title)
        column_layout.addWidget(self.subtitle)
        column_layout.addWidget(card)
        column_layout.addStretch(1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 28)
        layout.addWidget(column, 1)
        self.reload()
        self._fit_height()

    def showEvent(self, event):
        super().showEvent(event)
        schedule_fit(self)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        schedule_fit(self)

    def _fit_height(self):
        layout = self.layout()
        if layout is None:
            return
        height = layout.sizeHint().height()
        if self.minimumHeight() != height:
            self.setMinimumHeight(height)

    def reload(self):
        self._rows = list_suppliers(include_system=False)
        self._apply_filter()
        self._fit_height()

    def retranslate(self):
        self.title.setText(tr("dialog.suppliers.heading"))
        self.subtitle.setText(tr("dialog.suppliers.subtitle"))
        self.search.setPlaceholderText(tr("dialog.suppliers.search"))
        self.empty.setText(tr("dialog.suppliers.empty"))
        self.tax_edit.setPlaceholderText(tr("dialog.suppliers.nif_ph"))
        self.name_edit.setPlaceholderText(tr("dialog.suppliers.name_ph"))
        self.folder_edit.setPlaceholderText(tr("dialog.suppliers.folder_ph"))
        self.save_btn.setText(" " + tr("dialog.suppliers.save"))
        self.table.setHorizontalHeaderLabels(
            [tr("dialog.suppliers.nif"), tr("dialog.suppliers.name"), tr("dialog.suppliers.folder")]
        )
        self._apply_filter()

    def _apply_filter(self):
        query = self.search.text().strip().lower()
        rows = self._rows
        if query:
            rows = [
                row
                for row in self._rows
                if query in (row.get("tax_id") or "").lower()
                or query in (row.get("name") or "").lower()
                or query in (row.get("folder_name") or "").lower()
            ]
        self.table.setRowCount(len(rows))
        for index, row in enumerate(rows):
            self.table.setItem(index, 0, QTableWidgetItem(row["tax_id"]))
            self.table.setItem(index, 1, QTableWidgetItem(row["name"]))
            self.table.setItem(index, 2, QTableWidgetItem(row["folder_name"]))
        self.count_label.setText(tr("dialog.suppliers.count", count=len(rows)))
        self.table.setVisible(bool(rows))
        self.empty.setVisible(not rows)
        header = self.table.horizontalHeader().height() or 42
        body = max(len(rows), 1) * 42
        height = min(header + body + 8, 480)
        self.table.setMinimumHeight(height if rows else 0)
        self.table.setMaximumHeight(height if rows else 16777215)

    def _fill_from_row(self, row, _column):
        nif = self.table.item(row, 0)
        name = self.table.item(row, 1)
        folder = self.table.item(row, 2)
        if nif is None:
            return
        self.tax_edit.setText(nif.text())
        self.name_edit.setText(name.text() if name else "")
        self.folder_edit.setText(folder.text() if folder else "")

    def _clear_form_error(self):
        for field in (self.tax_edit, self.name_edit):
            field.setProperty("error", False)
            restyle(field)
        self.form_error.hide()

    def _save(self):
        tax_id = self.tax_edit.text().strip()
        name = self.name_edit.text().strip()
        folder = self.folder_edit.text().strip() or safe_filename(name)
        self.tax_edit.setProperty("error", not tax_id)
        self.name_edit.setProperty("error", not name)
        restyle(self.tax_edit)
        restyle(self.name_edit)
        if not tax_id or not name:
            self.form_error.setText(tr("dialog.missing_data.body"))
            self.form_error.show()
            return
        existing = find_supplier(tax_id)
        if existing and (existing.get("name") != name or existing.get("folder_name") != folder):
            answer = QMessageBox.question(
                self,
                tr("dialog.suppliers.confirm_update.title"),
                tr(
                    "dialog.suppliers.confirm_update.body",
                    tax=tax_id,
                    name=existing.get("name") or "",
                    folder=existing.get("folder_name") or "",
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer != QMessageBox.Yes:
                return
        upsert_supplier(tax_id, name, folder)
        self.tax_edit.clear()
        self.name_edit.clear()
        self.folder_edit.clear()
        self.reload()
        self.notice.emit(tr("dialog.saved.body", tax=tax_id), "success")
        self.changed.emit()
