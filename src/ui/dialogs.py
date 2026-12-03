import os
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDesktopServices, QColor
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from database import find_supplier, get_invoice, list_suppliers, upsert_supplier
from mailer import (
    ReportError,
    dismiss_report_prompt,
    report_cron,
    save_report_preferences,
    validate_cron,
    validate_email,
)
from file_service import safe_filename
from i18n import tr
from ui.formatters import format_date, format_money
from ui.icons import icon_pixmap, muted_icon, white_icon
from ui.motion import MotionDialog
from ui.theme import BLUE, MUTED, RED, SUCCESS, TEXT, WARNING
import paths


def restyle(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)


class RegisterSupplierDialog(MotionDialog):
    def __init__(self, tax_id, parent=None, name="", folder_name=""):
        super().__init__(parent)
        self.setWindowTitle(tr("dialog.register.title"))
        self.setMinimumWidth(460)
        self.tax_id = tax_id

        title = QLabel(tr("dialog.register.title"))
        title.setObjectName("pageTitle")
        intro = QLabel(tr("dialog.register.intro", tax=tax_id))
        intro.setWordWrap(True)
        intro.setObjectName("pageSubtitle")
        intro.setTextFormat(Qt.RichText)

        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText(tr("dialog.register.name_ph"))
        self.name_edit.textChanged.connect(self._clear_name_error)
        self.folder_edit = QLineEdit(folder_name)
        self.folder_edit.setPlaceholderText(tr("dialog.register.folder_ph"))
        self.name_error = QLabel("")
        self.name_error.setObjectName("fieldError")
        self.name_error.setWordWrap(True)
        self.name_error.hide()

        form = QFormLayout()
        form.setSpacing(10)
        form.addRow(tr("dialog.register.name"), self.name_edit)
        form.addRow("", self.name_error)
        form.addRow(tr("dialog.register.folder"), self.folder_edit)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.addLayout(form)

        buttons = QDialogButtonBox()
        save_btn = buttons.addButton(tr("dialog.save"), QDialogButtonBox.AcceptRole)
        cancel_btn = buttons.addButton(tr("dialog.cancel"), QDialogButtonBox.RejectRole)
        save_btn.setProperty("primary", True)
        save_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._accept)
        cancel_btn.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        layout.addWidget(title)
        layout.addWidget(intro)
        layout.addWidget(panel)
        layout.addWidget(buttons)

    def _clear_name_error(self):
        self.name_edit.setProperty("error", False)
        restyle(self.name_edit)
        self.name_error.hide()

    def _accept(self):
        name = self.name_edit.text().strip()
        if not name:
            self.name_edit.setProperty("error", True)
            restyle(self.name_edit)
            self.name_error.setText(tr("dialog.field_required"))
            self.name_error.show()
            QMessageBox.warning(
                self,
                tr("dialog.missing_name.title"),
                tr("dialog.missing_name.body"),
            )
            return
        folder = self.folder_edit.text().strip() or safe_filename(name)
        self.folder_edit.setText(folder)
        self.accept()

    def values(self):
        name = self.name_edit.text().strip()
        folder = self.folder_edit.text().strip() or safe_filename(name)
        return name, folder


class SupplierListDialog(MotionDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("dialog.suppliers.title"))
        self.resize(820, 560)
        self._rows = []

        title = QLabel(tr("dialog.suppliers.heading"))
        title.setObjectName("pageTitle")
        subtitle = QLabel(tr("dialog.suppliers.subtitle"))
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)

        self.count_label = QLabel()
        self.count_label.setObjectName("panelHint")

        self.search = QLineEdit()
        self.search.setObjectName("searchBox")
        self.search.setPlaceholderText(tr("dialog.suppliers.search"))
        self.search.setClearButtonEnabled(True)
        self.search.addAction(muted_icon("search"), QLineEdit.LeadingPosition)
        self.search.textChanged.connect(self._apply_filter)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            [
                tr("dialog.suppliers.nif"),
                tr("dialog.suppliers.name"),
                tr("dialog.suppliers.folder"),
            ]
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
        self.table.cellClicked.connect(self._fill_from_row)

        self.empty = QLabel(tr("dialog.suppliers.empty"))
        self.empty.setObjectName("emptyBody")
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.setWordWrap(True)
        self.empty.hide()

        self.tax_edit = QLineEdit()
        self.tax_edit.setPlaceholderText(tr("dialog.suppliers.nif_ph"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(tr("dialog.suppliers.name_ph"))
        self.folder_edit = QLineEdit()
        self.folder_edit.setPlaceholderText(tr("dialog.suppliers.folder_ph"))
        self.form_error = QLabel("")
        self.form_error.setObjectName("fieldError")
        self.form_error.setWordWrap(True)
        self.form_error.hide()
        for field in (self.tax_edit, self.name_edit, self.folder_edit):
            field.textChanged.connect(self._clear_form_error)

        save_btn = QPushButton(" " + tr("dialog.suppliers.save"))
        save_btn.setProperty("primary", True)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setIcon(white_icon("users"))
        save_btn.clicked.connect(self._save)
        close_btn = QPushButton(tr("dialog.close"))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)

        form = QHBoxLayout()
        form.setSpacing(8)
        form.addWidget(self.tax_edit)
        form.addWidget(self.name_edit, 1)
        form.addWidget(self.folder_edit)
        form.addWidget(save_btn)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.setSpacing(12)
        panel_layout.addWidget(self.search)
        panel_layout.addLayout(form)
        panel_layout.addWidget(self.form_error)
        panel_layout.addWidget(self.count_label)
        panel_layout.addWidget(self.table, 1)
        panel_layout.addWidget(self.empty)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(panel, 1)
        layout.addWidget(close_btn, 0, Qt.AlignRight)
        self.reload()

    def reload(self):
        self._rows = list_suppliers(include_system=False)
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
            nif = QTableWidgetItem(row["tax_id"])
            name = QTableWidgetItem(row["name"])
            folder = QTableWidgetItem(row["folder_name"])
            self.table.setItem(index, 0, nif)
            self.table.setItem(index, 1, name)
            self.table.setItem(index, 2, folder)
        self.count_label.setText(tr("dialog.suppliers.count", count=len(rows)))
        self.table.setVisible(bool(rows))
        self.empty.setVisible(not rows)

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
        missing = not tax_id or not name
        self.tax_edit.setProperty("error", not tax_id)
        self.name_edit.setProperty("error", not name)
        restyle(self.tax_edit)
        restyle(self.name_edit)
        if missing:
            self.form_error.setText(tr("dialog.missing_data.body"))
            self.form_error.show()
            QMessageBox.warning(
                self,
                tr("dialog.missing_data.title"),
                tr("dialog.missing_data.body"),
            )
            return
        existing = find_supplier(tax_id)
        if existing and (
            existing.get("name") != name or existing.get("folder_name") != folder
        ):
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
        QMessageBox.information(self, tr("dialog.saved.title"), tr("dialog.saved.body", tax=tax_id))


def _access_state(path):
    try:
        if not path.exists():
            return "missing"
        if os.access(path, os.W_OK):
            return "ok"
        return "locked"
    except OSError:
        return "locked"


class StorageSettingsDialog(MotionDialog):
    def __init__(self, parent=None, watching=False):
        super().__init__(parent)
        self.setWindowTitle(tr("dialog.storage.title"))
        self.setMinimumWidth(640)
        self._chosen = paths.current_storage_root()
        self._watching = bool(watching)

        title = QLabel(tr("dialog.storage.title"))
        title.setObjectName("pageTitle")
        intro = QLabel(tr("dialog.storage.intro"))
        intro.setWordWrap(True)
        intro.setTextFormat(Qt.RichText)
        intro.setObjectName("pageSubtitle")

        self.path_edit = QLineEdit(str(self._chosen))
        self.path_edit.setPlaceholderText(r"E:\Invoices")
        self.path_edit.textChanged.connect(self._on_path_typed)

        browse = QPushButton(" " + tr("dialog.storage.choose"))
        browse.setProperty("primary", True)
        browse.setCursor(Qt.PointingHandCursor)
        browse.setIcon(white_icon("folder"))
        browse.clicked.connect(self._browse)

        open_btn = QPushButton(" " + tr("dialog.storage.open"))
        open_btn.setCursor(Qt.PointingHandCursor)
        open_btn.setIcon(muted_icon("folder"))
        open_btn.clicked.connect(self._open_folder)

        reset_btn = QPushButton(tr("dialog.storage.reset"))
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self._reset_default)

        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        path_row.addWidget(self.path_edit, 1)
        path_row.addWidget(browse)

        actions = QHBoxLayout()
        actions.addWidget(open_btn)
        actions.addWidget(reset_btn)
        actions.addStretch()

        self.cards_host = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_host)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(8)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.setSpacing(12)
        panel_layout.addLayout(path_row)
        panel_layout.addLayout(actions)
        panel_layout.addWidget(self.cards_host)

        buttons = QDialogButtonBox()
        save_btn = buttons.addButton(tr("dialog.save"), QDialogButtonBox.AcceptRole)
        cancel_btn = buttons.addButton(tr("dialog.cancel"), QDialogButtonBox.RejectRole)
        save_btn.setProperty("primary", True)
        save_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._accept)
        cancel_btn.clicked.connect(self.reject)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(20, 20, 20, 12)
        body_layout.setSpacing(14)
        body_layout.addWidget(title)
        body_layout.addWidget(intro)
        body_layout.addWidget(panel)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(body)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 12)
        layout.setSpacing(0)
        layout.addWidget(scroll, 1)
        layout.addWidget(buttons)
        self._update_preview()

    def _on_path_typed(self, text):
        text = text.strip().strip('"')
        if not text:
            return
        self._chosen = Path(text)
        self._update_preview()

    def _clear_cards(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _update_preview(self):
        root = self._chosen
        folders = [
            (tr("dialog.storage.current"), root, None),
            (tr("dialog.storage.input"), root / "input", "input"),
            (tr("dialog.storage.output"), root / "output", "output"),
            (tr("dialog.storage.others"), root / "output" / "Others", None),
            (tr("dialog.storage.database"), root / "invoices.db", None),
        ]
        self._clear_cards()
        for title, path, kind in folders:
            self.cards_layout.addWidget(self._folder_card(title, path, kind))

    def _folder_card(self, title, path, kind):
        card = QFrame()
        card.setObjectName("folderCard")
        caption = QLabel(title)
        caption.setObjectName("detailCaption")
        value = QLabel(str(path))
        value.setObjectName("detailValue")
        value.setWordWrap(True)
        value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        state = _access_state(path)
        badge_name = {"ok": "accessOk", "missing": "accessMissing", "locked": "accessLocked"}[state]
        badge_key = {
            "ok": "dialog.storage.access_ok",
            "missing": "dialog.storage.access_missing",
            "locked": "dialog.storage.access_locked",
        }[state]
        badge = QLabel(tr(badge_key))
        badge.setObjectName(badge_name)
        badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.addWidget(caption, 1)
        top.addWidget(badge, 0, Qt.AlignTop)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        layout.addLayout(top)
        layout.addWidget(value)
        if kind == "output":
            note = QLabel(tr("dialog.storage.output_note"))
            note.setObjectName("panelHint")
            layout.addWidget(note)
        if kind == "input":
            layout.addWidget(self._watch_note(path))
        return card

    def _watch_note(self, input_path):
        note = QLabel()
        note.setObjectName("panelHint")
        note.setWordWrap(True)
        try:
            same = input_path.resolve() == paths.INPUT_FOLDER.resolve()
        except OSError:
            same = False
        if same and self._watching:
            note.setText(tr("dialog.storage.watching"))
        elif same:
            note.setText(tr("dialog.storage.stopped"))
        else:
            note.setText(tr("dialog.storage.other_folder"))
        return note

    def _browse(self):
        start = str(self._chosen if self._chosen.exists() else paths.APP_ROOT)
        dialog = QFileDialog(self, tr("dialog.storage.choose_title"), start)
        dialog.setFileMode(QFileDialog.Directory)
        dialog.setOption(QFileDialog.ShowDirsOnly, True)
        dialog.setOption(QFileDialog.DontResolveSymlinks, True)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        selected = dialog.selectedFiles()
        if not selected:
            return
        self._chosen = Path(selected[0])
        self.path_edit.blockSignals(True)
        self.path_edit.setText(str(self._chosen))
        self.path_edit.blockSignals(False)
        self._update_preview()

    def _reset_default(self):
        answer = QMessageBox.question(
            self,
            tr("dialog.storage.confirm_reset.title"),
            tr("dialog.storage.confirm_reset.body"),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self._chosen = paths.default_storage_root()
        self.path_edit.blockSignals(True)
        self.path_edit.setText(str(self._chosen))
        self.path_edit.blockSignals(False)
        self._update_preview()

    def _open_folder(self):
        try:
            folder = paths.ensure_writable(self._read_path())
        except OSError as error:
            QMessageBox.warning(self, tr("dialog.storage.cannot_open"), str(error))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def _read_path(self):
        typed = self.path_edit.text().strip().strip('"')
        if not typed:
            raise OSError(tr("dialog.storage.need_path"))
        return Path(typed)

    def _accept(self):
        try:
            chosen = self._read_path()
            paths.ensure_writable(chosen)
            self._chosen = paths.normalize_storage_root(chosen)
            self.path_edit.blockSignals(True)
            self.path_edit.setText(str(self._chosen))
            self.path_edit.blockSignals(False)
            self._update_preview()
        except OSError as error:
            QMessageBox.warning(self, tr("dialog.storage.cannot_use"), str(error))
            return
        self.accept()

    def selected_root(self):
        return paths.normalize_storage_root(self._read_path())


class ExportDialog(MotionDialog):
    export_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("export.title"))
        self.setMinimumWidth(520)

        title = QLabel(tr("export.title"))
        title.setObjectName("pageTitle")
        subtitle = QLabel(tr("export.subtitle"))
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self._card("users", tr("export.suppliers_title"), tr("export.suppliers_body")))
        layout.addWidget(self._card("file-text", tr("export.invoices_title"), tr("export.invoices_body")))

        self.export_btn = QPushButton(" " + tr("export.action"))
        self.export_btn.setProperty("primary", True)
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.setIcon(white_icon("download"))
        self.export_btn.clicked.connect(self.export_requested.emit)
        close_btn = QPushButton(tr("dialog.close"))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(close_btn)
        buttons.addWidget(self.export_btn)
        layout.addLayout(buttons)

    def _card(self, icon_name, title, body):
        card = QFrame()
        card.setObjectName("exportCard")
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, BLUE, 18))
        icon.setFixedSize(22, 22)
        heading = QLabel(title)
        heading.setObjectName("panelTitle")
        text = QLabel(body)
        text.setObjectName("panelHint")
        text.setWordWrap(True)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(8)
        top.addWidget(icon)
        top.addWidget(heading, 1)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)
        layout.addLayout(top)
        layout.addWidget(text)
        return card

    def set_busy(self, busy):
        self.export_btn.setEnabled(not busy)
        self.export_btn.setText((" " + tr("export.working")) if busy else (" " + tr("export.action")))


class ReportEmailDialog(MotionDialog):
    """Ask once for the report address. Close dismisses it until tomorrow."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._saved = False
        self.setWindowTitle(tr("report.prompt.title"))
        self.setMinimumWidth(480)

        title = QLabel(tr("report.prompt.title"))
        title.setObjectName("pageTitle")
        intro = QLabel(tr("report.prompt.intro"))
        intro.setObjectName("pageSubtitle")
        intro.setWordWrap(True)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText(tr("report.prompt.email_ph"))
        self.email_error = QLabel("")
        self.email_error.setObjectName("fieldError")
        self.email_error.setWordWrap(True)
        self.email_error.hide()

        self.cron_edit = QLineEdit(report_cron())
        self.cron_error = QLabel("")
        self.cron_error.setObjectName("fieldError")
        self.cron_error.setWordWrap(True)
        self.cron_error.hide()
        hint = QLabel(tr("report.prompt.cron_hint"))
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)

        form = QFormLayout()
        form.setSpacing(8)
        form.addRow(tr("report.prompt.email"), self.email_edit)
        form.addRow("", self.email_error)
        form.addRow(tr("report.prompt.cron"), self.cron_edit)
        form.addRow("", self.cron_error)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.setSpacing(8)
        panel_layout.addLayout(form)
        panel_layout.addWidget(hint)

        save_btn = QPushButton(tr("dialog.save"))
        save_btn.setProperty("primary", True)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save)
        close_btn = QPushButton(tr("dialog.close"))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(close_btn)
        buttons.addWidget(save_btn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        layout.addWidget(title)
        layout.addWidget(intro)
        layout.addWidget(panel)
        layout.addLayout(buttons)
        self.email_edit.setFocus()

    def _show_error(self, label, text):
        label.setText(text)
        label.show()

    def _save(self):
        self.email_error.hide()
        self.cron_error.hide()
        ready = True
        try:
            validate_email(self.email_edit.text())
        except ReportError as error:
            self._show_error(self.email_error, str(error))
            ready = False
        try:
            validate_cron(self.cron_edit.text())
        except ReportError as error:
            self._show_error(self.cron_error, str(error))
            ready = False
        if not ready:
            return
        try:
            save_report_preferences(self.email_edit.text(), self.cron_edit.text())
        except ReportError as error:
            self._show_error(self.email_error, str(error))
            return
        self._saved = True
        self.accept()

    def reject(self):
        if not self._saved:
            dismiss_report_prompt()
        super().reject()


_STATUS_STYLE = {
    "processed": ("status.processed", SUCCESS, "#E8F7EF"),
    "pending": ("status.pending", BLUE, "#EEF2FF"),
    "unknown_supplier": ("status.unknown_supplier", RED, "#FDECEC"),
    "others": ("status.others", MUTED, "#F3F4F6"),
    "duplicate": ("status.duplicate", WARNING, "#FFF7ED"),
    "error": ("status.error", RED, "#FDECEC"),
}


class InvoiceDetailsDialog(MotionDialog):
    open_requested = Signal(str)
    register_requested = Signal(dict)

    def __init__(self, row, parent=None):
        super().__init__(parent)
        self._row = dict(row or {})
        self.action = ""
        record = None
        if self._row.get("id"):
            try:
                record = get_invoice(self._row["id"])
            except Exception:
                record = None
        data = record or self._row
        self._data = data
        status = data.get("status") or ""
        final_path = data.get("final_path") or ""
        source_path = data.get("source_path") or ""
        self._stored = final_path or source_path or ""

        self.setWindowTitle(tr("details.title"))
        self.setMinimumWidth(560)

        title = QLabel(tr("details.title"))
        title.setObjectName("pageTitle")
        pill_key, pill_fg, pill_bg = _STATUS_STYLE.get(status, ("status.error", TEXT, "#F3F4F6"))
        pill = QLabel(tr(pill_key) if status else tr("details.unavailable"))
        pill.setAlignment(Qt.AlignCenter)
        pill.setStyleSheet(
            f"background: {pill_bg}; color: {pill_fg}; border-radius: 10px; padding: 4px 10px; font-weight: 700;"
        )

        head = QHBoxLayout()
        head.addWidget(title, 1)
        head.addWidget(pill, 0, Qt.AlignVCenter)

        supplier = data.get("supplier_name") or data.get("name") or ""
        tax = data.get("pending_tax_id") or data.get("tax_id") or ""
        if not tax or str(tax).startswith("__"):
            tax = ""
        amounts_hidden = status == "others"

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        fields = [
            (tr("details.supplier"), supplier),
            (tr("details.nif"), tax),
            (tr("details.number"), data.get("invoice_id")),
            (tr("details.date"), format_date(data["invoice_date"]) if data.get("invoice_date") else ""),
            (tr("details.total"), "" if amounts_hidden else self._money(data.get("total_incl_vat"))),
            (tr("details.vat"), "" if amounts_hidden else self._money(data.get("total_vat"))),
            (tr("details.excl"), "" if amounts_hidden else self._money(data.get("total_excl_vat"))),
        ]
        for index, (caption, value) in enumerate(fields):
            grid.addLayout(self._field(caption, value), index // 2, index % 2)
        grid.addLayout(self._field(tr("details.source"), source_path), 4, 0, 1, 2)
        grid.addLayout(self._field(tr("details.dest"), final_path), 5, 0, 1, 2)

        panel = QFrame()
        panel.setObjectName("detailPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.addLayout(grid)

        self.open_btn = QPushButton(" " + tr("details.open"))
        self.open_btn.setCursor(Qt.PointingHandCursor)
        self.open_btn.setIcon(muted_icon("eye"))
        self.open_btn.setVisible(bool(self._stored))
        self.open_btn.clicked.connect(self._open)
        self.register_btn = QPushButton(" " + tr("details.register"))
        self.register_btn.setProperty("primary", True)
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.setVisible(status == "unknown_supplier")
        self.register_btn.clicked.connect(self._register)
        if status != "unknown_supplier":
            self.open_btn.setProperty("primary", True)
        close_btn = QPushButton(tr("dialog.close"))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(close_btn)
        buttons.addWidget(self.open_btn)
        buttons.addWidget(self.register_btn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        layout.addLayout(head)
        layout.addWidget(panel)
        layout.addLayout(buttons)

    def _money(self, value):
        if value is None or value == "":
            return ""
        try:
            return format_money(value)
        except (TypeError, ValueError):
            return ""

    def _field(self, caption, value):
        cap = QLabel(caption)
        cap.setObjectName("detailCaption")
        shown = value if value not in (None, "") else tr("details.unavailable")
        val = QLabel(str(shown))
        val.setObjectName("detailValue")
        val.setWordWrap(True)
        val.setTextInteractionFlags(Qt.TextSelectableByMouse)
        box = QVBoxLayout()
        box.setSpacing(2)
        box.addWidget(cap)
        box.addWidget(val)
        return box

    def _open(self):
        if self._stored:
            self.open_requested.emit(self._stored)

    def _register(self):
        self.action = "register"
        self.accept()
