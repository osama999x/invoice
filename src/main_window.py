import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QFont, QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from database import export_data, get_stats, init_db, list_pending_for_tax_id, list_suppliers
from i18n import language, set_language, tr, translator
from mailer import ReportService, should_prompt_today
from intake import FolderWatch, InvoiceWorker, stage_pdf
import paths
from processor import resolve_pending_for_supplier
import allowance
import license_client
from ui.dialogs import InvoiceDetailsDialog, ReportEmailDialog, RegisterSupplierDialog
from ui.export_page import ExportPage
from ui.motion import fade_in, rise_in
from ui.invoice_table import InvoiceTable
from ui.settings_page import SettingsPage
from ui.storage_page import StoragePage
from ui.suppliers_page import SuppliersPage
from ui.theme import STYLESHEET
from ui.widgets import (
    ActivityLog,
    DropZone,
    FittingScrollArea,
    InvoicePreview,
    ProcessingQueue,
    Sidebar,
    StatsRow,
    ToastHost,
    TopBar,
    WatchPanel,
    window_icon,
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("app.title"))
        self.resize(1440, 900)
        self.setMinimumSize(1024, 620)
        self._current_pdf = ""
        self._stats = {}
        icon = window_icon()
        if not icon.isNull():
            self.setWindowIcon(icon)

        self.worker = InvoiceWorker()
        self.watch = FolderWatch(self.worker)

        self.sidebar = Sidebar()
        self.topbar = TopBar()
        self.stats = StatsRow()
        self.queue = ProcessingQueue()
        self.drop_zone = DropZone()
        self.watch_panel = WatchPanel()
        self.preview = InvoicePreview()
        self.invoices = InvoiceTable()
        self.activity = ActivityLog()

        self.worker.log_message.connect(self.activity.append_line)
        self.worker.changed.connect(self.refresh)
        self.worker.active.connect(self._on_active)
        self.worker.processing.connect(self._on_processing)

        self.watch_panel.toggle_requested.connect(self.toggle_watching)
        self.watch_panel.storage_requested.connect(self.show_storage)
        self.sidebar.storage_requested.connect(self.show_storage)
        self.sidebar.suppliers_requested.connect(self.show_suppliers)
        self.sidebar.export_requested.connect(self.show_export)
        self.sidebar.dashboard_requested.connect(self.show_dashboard)
        self.sidebar.settings_requested.connect(self.show_settings)
        self.sidebar.language_requested.connect(self._choose_language)
        translator.changed.connect(self.apply_language)

        self.drop_zone.files_dropped.connect(self.accept_files)
        self.drop_zone.browse_requested.connect(self.browse_files)
        self.invoices.open_requested.connect(self.open_invoice)
        self.invoices.preview_requested.connect(self.preview_stored)
        self.invoices.details_requested.connect(self.show_invoice_details)
        self.invoices.register_supplier_requested.connect(self.register_unknown_supplier)
        self.preview.open_requested.connect(self.open_invoice)
        self.invoices.suppliers_requested.connect(self.show_suppliers)
        self.invoices.export_requested.connect(self.show_export)

        # Upload + preview share one band and grow together.
        upload_row = QWidget()
        upload_row.setMinimumHeight(220)
        upload_row.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        upload_layout = QHBoxLayout(upload_row)
        upload_layout.setContentsMargins(0, 0, 0, 0)
        upload_layout.setSpacing(16)
        upload_layout.addWidget(self.drop_zone, 3)
        upload_layout.addWidget(self.preview, 2)

        # Lower band: invoices take most space, activity stays readable.
        lower = QWidget()
        lower.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lower_layout = QVBoxLayout(lower)
        lower_layout.setContentsMargins(0, 0, 0, 0)
        lower_layout.setSpacing(16)
        self.invoices.setMinimumHeight(220)
        self.invoices.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.activity.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        lower_layout.addWidget(self.invoices, 4)
        lower_layout.addWidget(self.activity, 1)

        content_wrap = QWidget()
        content_wrap.setObjectName("root")
        content = QVBoxLayout(content_wrap)
        content.setContentsMargins(28, 24, 28, 24)
        content.setSpacing(16)
        content.addWidget(self.topbar, 0)
        content.addWidget(self.stats, 0)
        content.addWidget(self.queue, 0)
        content.addWidget(upload_row, 2)
        content.addWidget(self.watch_panel, 0)
        content.addWidget(lower, 5)

        scroll = FittingScrollArea()
        scroll.setWidget(content_wrap)

        self.suppliers_page = SuppliersPage()
        self.suppliers_page.notice.connect(self._settings_notice)
        self.suppliers_page.changed.connect(self._file_known_suppliers)
        suppliers_scroll = FittingScrollArea()
        suppliers_scroll.setWidget(self.suppliers_page)

        self.storage_page = StoragePage()
        self.storage_page.save_requested.connect(self._apply_storage)
        storage_scroll = FittingScrollArea()
        storage_scroll.setWidget(self.storage_page)

        self.export_page = ExportPage()
        self.export_page.export_requested.connect(self._export_to_folder)
        export_scroll = FittingScrollArea()
        export_scroll.setWidget(self.export_page)

        self.settings_page = SettingsPage()
        self.settings_page.notice.connect(self._settings_notice)
        settings_scroll = FittingScrollArea()
        settings_scroll.setWidget(self.settings_page)

        self.pages = QStackedWidget()
        self.pages.addWidget(scroll)
        self.pages.addWidget(suppliers_scroll)
        self.pages.addWidget(storage_scroll)
        self.pages.addWidget(export_scroll)
        self.pages.addWidget(settings_scroll)

        shell_wrap = QWidget()
        shell_wrap.setObjectName("root")
        shell = QHBoxLayout(shell_wrap)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        shell.addWidget(self.sidebar, 0)
        shell.addWidget(self.pages, 1)
        self.setCentralWidget(shell_wrap)
        self.toasts = ToastHost(shell_wrap)

        self._refresh_timer = QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.setInterval(40)
        self._refresh_timer.timeout.connect(self._refresh_now)
        self._install_shortcuts()
        self.topbar.set_storage_path(paths.ROOT)
        self.watch_panel.set_input_path(paths.INPUT_FOLDER)
        self.refresh()
        self.start_watching()
        QTimer.singleShot(40, self._entrance)
        self.activity.append_line(tr("log.documents", path=paths.ROOT))
        self.activity.append_line(
            tr("log.demo_remaining", left=allowance.remaining(), limit=allowance.limit_total())
        )
        QTimer.singleShot(700, license_client.register_quiet)
        self.activity.append_line(tr("log.watching", path=paths.INPUT_FOLDER))

    def _choose_language(self, code):
        if code == language():
            return
        try:
            set_language(code)
        except OSError as error:
            QMessageBox.warning(self, tr("msg.language_failed"), str(error))

    def apply_language(self, _code=None):
        self.setWindowTitle(tr("app.title"))
        self.sidebar.retranslate()
        self.topbar.retranslate()
        self.stats.retranslate()
        self.drop_zone.retranslate()
        self.watch_panel.retranslate()
        self.preview.retranslate()
        self.queue.retranslate()
        self.invoices.retranslate()
        self.activity.retranslate()
        self.suppliers_page.retranslate()
        self.storage_page.retranslate()
        self.export_page.retranslate()
        self.settings_page.retranslate()
        self.refresh()

    def _show_page(self, index, section):
        changed = self.pages.currentIndex() != index
        self.pages.setCurrentIndex(index)
        self.sidebar.set_section(section)
        if not changed:
            return
        page = self.pages.currentWidget()

        def _pin_top(area=page):
            bar = getattr(area, "verticalScrollBar", None)
            if callable(bar):
                bar().setValue(bar().minimum())

        _pin_top()
        QTimer.singleShot(0, _pin_top)
        rise_in(page)

    def show_dashboard(self):
        self._show_page(0, "nav.dashboard")
        self.topbar.title.setText(tr("nav.dashboard"))

    def show_suppliers(self):
        self.suppliers_page.reload()
        self._show_page(1, "nav.suppliers")

    def show_storage(self):
        self.storage_page.reload(self.watch.running)
        self._show_page(2, "nav.storage")

    def show_export(self):
        self._show_page(3, "nav.export")

    def show_settings(self):
        self.settings_page.reload()
        self._show_page(4, "nav.settings")

    def _settings_notice(self, text, level):
        if level == "idle" or not text:
            return
        self.toasts.show_toast(text, "error" if level == "error" else "success")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "toasts", None) is not None:
            self.toasts.reposition()

    def _entrance(self):
        fade_in(self.topbar, 0, 200)
        for index, card in enumerate(self.stats.cards()):
            fade_in(card, 30 * index, 200)
        fade_in(self.queue, 80, 200)
        fade_in(self.drop_zone, 110, 210)
        fade_in(self.preview, 140, 210)
        fade_in(self.watch_panel, 170, 200)

    def refresh(self):
        """Coalesce bursts of worker signals into one database read."""
        timer = getattr(self, "_refresh_timer", None)
        if timer is None:
            self._refresh_now()
            return
        timer.start()

    def _refresh_now(self):
        stats = get_stats()
        self._stats = stats
        self.stats.show_stats(stats)
        self.invoices.reload()
        self.queue.show_state(self.worker.snapshot(), stats, self._current_pdf)
        left = allowance.remaining()
        was = getattr(self, "_demo_left", left)
        self._demo_left = left
        self.drop_zone.set_preview(left, allowance.limit_total())
        if was > 0 and left <= 0:
            QMessageBox.information(
                self,
                tr("demo.dialog.title"),
                allowance.block_reason(),
            )

    def _install_shortcuts(self):
        self._shortcuts = []
        pages = (
            ("Ctrl+1", self.show_dashboard),
            ("Ctrl+2", self.show_suppliers),
            ("Ctrl+3", self.show_storage),
            ("Ctrl+4", self.show_export),
            ("Ctrl+5", self.show_settings),
        )
        for sequence, handler in pages:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.setContext(Qt.ApplicationShortcut)
            shortcut.activated.connect(handler)
            self._shortcuts.append(shortcut)
        find = QShortcut(QKeySequence("Ctrl+F"), self)
        find.setContext(Qt.ApplicationShortcut)
        find.activated.connect(self._focus_invoice_search)
        self._shortcuts.append(find)
        again = QShortcut(QKeySequence("F5"), self)
        again.setContext(Qt.ApplicationShortcut)
        again.activated.connect(self.refresh)
        self._shortcuts.append(again)

    def _focus_invoice_search(self):
        self.show_dashboard()
        self.invoices.search.setFocus()

    def _on_processing(self, path):
        self._current_pdf = path or ""
        self.preview.show_processing(path)
        self.queue.show_state(self.worker.snapshot(), self._stats, self._current_pdf)

    def _on_active(self, busy):
        self.topbar.set_busy(busy)
        self.drop_zone.set_busy(busy)
        self.queue.show_state(self.worker.snapshot(), self._stats, self._current_pdf)

    def preview_stored(self, stored):
        if not stored:
            self.preview.show_missing(None)
            return
        path = paths.resolve_stored_path(stored)
        if not path.exists():
            self.preview.show_missing(path)
            return
        self.preview.show_path(path)

    def show_invoice_details(self, row):
        dialog = InvoiceDetailsDialog(row, self)
        dialog.open_requested.connect(self.open_invoice)
        dialog.exec()
        if dialog.action == "register":
            self.register_unknown_supplier(row)

    def start_watching(self):
        try:
            self.watch.start()
        except Exception as error:
            self._set_watching_ui(False)
            self.activity.append_line(tr("log.watch_failed", error=error))
            QMessageBox.warning(
                self,
                tr("msg.watch_failed.title"),
                tr("msg.watch_failed.body", path=paths.INPUT_FOLDER, error=error),
            )
            return
        self._set_watching_ui(True)
        self.watch_panel.set_input_path(paths.INPUT_FOLDER)
        self.activity.append_line(tr("log.watching", path=paths.INPUT_FOLDER))

    def stop_watching(self):
        self.watch.stop()
        self._set_watching_ui(False)
        self.activity.append_line(tr("log.stopped"))

    def _set_watching_ui(self, watching):
        self.sidebar.set_watching(watching)
        self.watch_panel.set_watching(watching)

    def toggle_watching(self):
        if self.watch.running:
            self.stop_watching()
        else:
            self.start_watching()

    def _apply_storage(self, chosen):
        try:
            paths.refresh_paths()
        except OSError:
            pass
        previous = paths.ROOT.resolve()
        was_watching = self.watch.running
        self.watch.stop()

        try:
            paths.set_storage_root(chosen)
            init_db()
            saved = paths.current_storage_root()
            if saved != chosen:
                raise OSError(tr("err.storage_mismatch", wanted=chosen, saved=saved))
        except Exception as error:
            try:
                paths.set_storage_root(previous)
                init_db()
            except Exception:
                pass
            if was_watching:
                self.start_watching()
            self.topbar.set_storage_path(paths.ROOT)
            self.watch_panel.set_input_path(paths.INPUT_FOLDER)
            self.storage_page.reload(self.watch.running)
            QMessageBox.critical(self, tr("msg.storage_failed"), str(error))
            return

        self.topbar.set_storage_path(paths.ROOT)
        self.watch_panel.set_input_path(paths.INPUT_FOLDER)
        self.storage_page.reload(self.watch.running)
        self.refresh()
        self.activity.append_line(tr("log.saved_root", path=paths.ROOT))
        self.activity.append_line(tr("log.settings_file", path=paths.SETTINGS_PATH))
        if was_watching:
            self.start_watching()
        else:
            self._set_watching_ui(False)

        QMessageBox.information(
            self,
            tr("msg.storage_updated.title"),
            tr(
                "msg.storage_updated.body",
                root=paths.ROOT,
                input=paths.INPUT_FOLDER,
                output=paths.OUTPUT_ROOT,
            ),
        )

    def browse_files(self):
        selected, _filter = QFileDialog.getOpenFileNames(
            self,
            tr("dialog.choose_invoices"),
            str(paths.INPUT_FOLDER),
            tr("dialog.pdf_filter"),
        )
        if selected:
            self.accept_files([Path(path) for path in selected])

    def accept_files(self, file_paths):
        if allowance.remaining() <= 0:
            self._show_demo_limit()
            return
        added = []
        problems = []
        for source in file_paths:
            source = Path(source)
            if source.suffix.lower() != ".pdf":
                self.activity.append_line(tr("log.not_pdf", name=source.name))
                problems.append(tr("toast.not_pdf", name=source.name))
                continue
            try:
                staged = stage_pdf(source)
            except Exception as error:
                self.activity.append_line(tr("log.could_not_add", name=source.name, error=error))
                problems.append(tr("toast.could_not_add", name=source.name))
                continue
            result = self.worker.submit(staged)
            if result in ("accepted", "processing"):
                added.append(staged.name)
            else:
                self.activity.append_line(tr("log.already_processed", name=staged.name))
                problems.append(tr("toast.already_processed", name=staged.name))
        if added:
            self.drop_zone.show_files(added)
            key = "toast.added_one" if len(added) == 1 else "toast.added_many"
            self.toasts.show_toast(tr(key, count=len(added)), "success")
        if problems:
            level = "warning" if added else "error"
            self.drop_zone.show_feedback(level, problems[0])
            self.toasts.show_toast(problems[0], level)
        elif added:
            self.drop_zone.show_feedback("ok", tr("drop.added"))

    def _show_demo_limit(self):
        message = allowance.block_reason()
        self.activity.append_line(tr("demo.stopped_title"))
        self.drop_zone.show_feedback("error", tr("demo.stopped_title"))
        self.toasts.show_toast(tr("demo.stopped_title"), "error")
        QMessageBox.information(self, tr("demo.dialog.title"), message)

    def open_invoice(self, stored):
        if not stored:
            self.activity.append_line(tr("log.no_pdf"))
            return
        path = paths.resolve_stored_path(stored)
        if not path.exists():
            self.activity.append_line(tr("log.pdf_missing", path=path))
            return
        self.preview.show_path(path)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def register_unknown_supplier(self, row):
        tax_id = row.get("pending_tax_id") or row.get("tax_id")
        if not tax_id or tax_id.startswith("__"):
            QMessageBox.warning(self, tr("msg.missing_nif.title"), tr("msg.missing_nif.body"))
            return

        dialog = RegisterSupplierDialog(tax_id, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        name, folder = dialog.values()
        try:
            _supplier, results = resolve_pending_for_supplier(tax_id, name, folder)
        except Exception as error:
            QMessageBox.critical(self, tr("msg.register_failed"), str(error))
            return

        self.activity.append_line(tr("log.registered", tax=tax_id, name=name))
        for line in results:
            self.activity.append_line(line)
        self.refresh()

    def _file_known_suppliers(self):
        for supplier in list_suppliers(include_system=False):
            if supplier["folder_name"] == "_pending":
                continue
            pending = list_pending_for_tax_id(supplier["tax_id"])
            if not pending:
                continue
            _supplier, results = resolve_pending_for_supplier(
                supplier["tax_id"], supplier["name"], supplier["folder_name"]
            )
            for line in results:
                self.activity.append_line(line)
        self.refresh()

    def _export_to_folder(self):
        self.export_page.set_busy(True)
        target = QFileDialog.getExistingDirectory(
            self,
            tr("dialog.export_folder"),
            str(paths.ROOT),
        )
        if not target:
            self.export_page.set_busy(False)
            return
        try:
            suppliers_path, invoices_path = export_data(target)
        except Exception as error:
            self.export_page.set_busy(False)
            self.toasts.show_toast(tr("msg.export_failed"), "error")
            QMessageBox.critical(self, tr("msg.export_failed"), str(error))
            return
        self.export_page.set_busy(False)
        self.activity.append_line(
            tr("log.exported", suppliers=suppliers_path.name, invoices=invoices_path.name)
        )
        self.toasts.show_toast(tr("msg.export_done.title"), "success")
        QMessageBox.information(
            self,
            tr("msg.export_done.title"),
            tr("msg.export_done.body", suppliers=suppliers_path, invoices=invoices_path),
        )

    def start_reports(self):
        self._reports = ReportService(self)
        self._reports.message.connect(self.activity.append_line)
        self._reports.start()
        QTimer.singleShot(600, self._prompt_report_email)

    def _prompt_report_email(self):
        if not should_prompt_today():
            return
        dialog = ReportEmailDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._reports.check()

    def closeEvent(self, event):
        reports = getattr(self, "_reports", None)
        if reports is not None:
            reports.stop()
            try:
                reports.message.disconnect(self.activity.append_line)
            except (RuntimeError, TypeError):
                pass
        for signal, slot in (
            (self.worker.log_message, self.activity.append_line),
            (self.worker.changed, self.refresh),
            (self.worker.active, self._on_active),
            (self.worker.processing, self._on_processing),
        ):
            try:
                signal.disconnect(slot)
            except (RuntimeError, TypeError):
                pass
        self.preview.shutdown()
        self.watch.stop()
        event.accept()


def main():
    import sqlite3

    try:
        paths.refresh_paths()
    except OSError as error:
        _boot_error = error
    else:
        _boot_error = None

    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    set_language(paths.load_settings().get("language", "en"), persist=False)
    app.setApplicationName(paths.APP_NAME)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)
    icon = window_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    if _boot_error is not None:
        QMessageBox.warning(
            None,
            tr("msg.storage_problem.title"),
            tr("msg.storage_problem.body", error=_boot_error),
        )
        paths.set_storage_root(paths.default_storage_root())

    try:
        init_db()
    except sqlite3.Error as error:
        failed = Path(paths.DB_PATH)
        fallback = Path(paths.default_storage_root())
        if failed.parent.resolve() != fallback.resolve():
            QMessageBox.warning(
                None,
                tr("msg.db_problem.title"),
                tr("msg.db_problem.body", path=failed, error=error),
            )
            paths.set_storage_root(fallback)
            try:
                init_db()
            except sqlite3.Error as retry_error:
                QMessageBox.critical(
                    None,
                    tr("msg.db_problem.title"),
                    tr("msg.db_unusable.body", path=paths.DB_PATH, error=retry_error),
                )
                return
        else:
            QMessageBox.critical(
                None,
                tr("msg.db_problem.title"),
                tr("msg.db_unusable.body", path=failed, error=error),
            )
            return

    window = MainWindow()
    window.show()
    window.start_reports()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
