"""Settings page for the report address, local schedule, and SMTP status."""

import threading
from datetime import datetime

from PySide6.QtCore import QDate, QDateTime, Qt, QTime, QTimer, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDateTimeEdit,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from i18n import tr
from cronexpr import next_future_slot
from mailer import (
    ReportError,
    cron_for_choice,
    resolve_timezone,
    format_local,
    local_now,
    report_cron,
    report_recipient,
    report_timezone,
    report_timezone_name,
    save_report_settings,
    schedule_mode,
    send_test_email,
    smtp_configuration,
    smtp_password,
    timezone_label,
    timezone_names,
    validate_email,
)
from ui.icons import icon_pixmap, white_icon
from ui.motion import schedule_fit
from ui.theme import BLUE
from ui.widgets import restyle


def _qdatetime(when):
    """Show the selected timezone's wall clock, not the computer's timezone."""
    if when.tzinfo is not None:
        when = when.astimezone(report_timezone())
    return QDateTime(QDate(when.year, when.month, when.day), QTime(when.hour, when.minute))


class SettingsPage(QWidget):
    notice = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("root")
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self._loading = False

        self.title = QLabel(tr("nav.settings"))
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.title.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.subtitle = QLabel(tr("settings.subtitle"))
        self.subtitle.setObjectName("pageSubtitle")
        self.subtitle.setWordWrap(True)
        self.subtitle.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.subtitle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        self.current_caption = QLabel(tr("settings.email_current"))
        self.current_caption.setObjectName("panelHint")
        self.current_email = QLabel(tr("settings.email_empty"))
        self.current_email.setObjectName("panelTitle")
        self.current_email.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.current_email.setWordWrap(True)
        self.email_help = QLabel(tr("settings.email_help"))
        self.email_help.setObjectName("panelHint")
        self.email_help.setWordWrap(True)
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText(tr("report.prompt.email_ph"))
        self.email_edit.setMinimumWidth(0)
        self.email_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.email_error = QLabel("")
        self.email_error.setObjectName("fieldError")
        self.email_error.setWordWrap(True)
        self.email_error.hide()

        self.email_label = QLabel(tr("report.prompt.email"))
        email_form = QFormLayout()
        email_form.setSpacing(8)
        email_form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        email_form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        email_form.addRow(self.email_label, self.email_edit)
        email_form.addRow("", self.email_error)
        self._email_form = email_form
        self.email_card = self._card(
            "inbox",
            self._email_title,
            [self.current_caption, self.current_email, self.email_help, email_form],
        )

        self.mode = QComboBox()
        self.mode.setMinimumWidth(0)
        self.mode.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._fill_modes()
        self.mode.currentIndexChanged.connect(self._on_mode)
        self.when_label = QLabel(tr("settings.when"))
        self.when_edit = QDateTimeEdit(_qdatetime(local_now()))
        self.when_edit.setCalendarPopup(True)
        self.when_edit.setDisplayFormat("dd/MM/yyyy HH:mm")
        self.when_edit.setMinimumWidth(0)
        self.when_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.when_edit.dateTimeChanged.connect(lambda _value: self._refresh_preview())
        self.zone = QComboBox()
        self.zone.setEditable(True)
        self.zone.setInsertPolicy(QComboBox.NoInsert)
        self.zone.setMinimumWidth(0)
        self.zone.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.zone.completer().setFilterMode(Qt.MatchContains)
        self.zone.completer().setCaseSensitivity(Qt.CaseInsensitive)
        self._fill_zones()
        self.zone.currentIndexChanged.connect(lambda _index: self._refresh_preview())
        self.zone_help = QLabel(tr("settings.timezone_help"))
        self.zone_help.setObjectName("panelHint")
        self.zone_help.setWordWrap(True)
        self.cron_label = QLabel(tr("settings.expression"))
        self.cron_edit = QLineEdit(report_cron())
        self.cron_edit.setMinimumWidth(0)
        self.cron_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.cron_edit.textChanged.connect(lambda _text: self._refresh_preview())
        self.cron_error = QLabel("")
        self.cron_error.setObjectName("fieldError")
        self.cron_error.setWordWrap(True)
        self.cron_error.hide()
        self.hint = QLabel()
        self.hint.setObjectName("panelHint")
        self.hint.setWordWrap(True)
        self.expression = QLabel()
        self.expression.setObjectName("panelTitle")
        self.expression.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.expression.setWordWrap(True)
        self.next_caption = QLabel(tr("settings.next"))
        self.next_caption.setObjectName("panelHint")
        self.next_value = QLabel(tr("settings.next_none"))
        self.next_value.setObjectName("panelTitle")
        self.next_value.setWordWrap(True)
        self.zone_caption = QLabel(tr("settings.timezone"))
        self.zone_caption.setObjectName("panelHint")
        self.zone_value = QLabel(timezone_label())
        self.zone_value.setObjectName("panelTitle")
        self.zone_value.setWordWrap(True)

        self.mode_label = QLabel(tr("settings.mode"))
        self.zone_label = QLabel(tr("settings.timezone"))
        schedule_form = QFormLayout()
        schedule_form.setSpacing(8)
        schedule_form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        schedule_form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        schedule_form.addRow(self.mode_label, self.mode)
        schedule_form.addRow(self.when_label, self.when_edit)
        schedule_form.addRow(self.zone_label, self.zone)
        schedule_form.addRow(self.cron_label, self.cron_edit)
        schedule_form.addRow("", self.cron_error)
        self._schedule_form = schedule_form
        self.schedule_card = self._card(
            "clock",
            self._schedule_title,
            [
                schedule_form,
                self.zone_help,
                self.hint,
                self.expression,
                self.next_caption,
                self.next_value,
                self.zone_caption,
                self.zone_value,
            ],
        )

        self.smtp_state = QLabel()
        self.smtp_state.setObjectName("panelTitle")
        self.smtp_host = QLabel()
        self.smtp_host.setObjectName("panelHint")
        self.smtp_host.setWordWrap(True)
        self.smtp_account = QLabel()
        self.smtp_account.setObjectName("panelHint")
        self.smtp_account.setWordWrap(True)
        self.smtp_security = QLabel()
        self.smtp_security.setObjectName("panelHint")
        self.smtp_security.setWordWrap(True)
        self.password_label = QLabel(tr("settings.password"))
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setPlaceholderText(tr("settings.password_ph"))
        self.password_edit.setMinimumWidth(0)
        self.password_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.password_help = QLabel(tr("settings.password_help"))
        self.password_help.setObjectName("panelHint")
        self.password_help.setWordWrap(True)
        password_form = QFormLayout()
        password_form.setSpacing(8)
        password_form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        password_form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        password_form.addRow(self.password_label, self.password_edit)
        self.test_btn = QPushButton(" " + tr("settings.test"))
        self.test_btn.setCursor(Qt.PointingHandCursor)
        self.test_btn.setIcon(white_icon("mail"))
        self.test_btn.setProperty("primary", True)
        self.test_btn.clicked.connect(self._send_test)
        self.test_status = QLabel("")
        self.test_status.setObjectName("panelHint")
        self.test_status.setWordWrap(True)
        test_row = QHBoxLayout()
        test_row.addWidget(self.test_btn, 0, Qt.AlignLeft)
        test_row.addStretch(1)
        self.smtp_card = self._card(
            "mail",
            self._smtp_title,
            [
                self.smtp_state,
                self.smtp_host,
                self.smtp_account,
                self.smtp_security,
                password_form,
                self.password_help,
                test_row,
                self.test_status,
            ],
        )

        self.save_btn = QPushButton(tr("settings.save"))
        self.save_btn.setProperty("primary", True)
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setIcon(white_icon("check"))
        self.save_btn.clicked.connect(self._save)
        actions = QHBoxLayout()
        actions.addWidget(self.save_btn, 0, Qt.AlignLeft)
        actions.addStretch(1)

        column = QWidget()
        column.setMinimumWidth(0)
        column.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        column_layout = QVBoxLayout(column)
        column_layout.setContentsMargins(0, 0, 0, 0)
        column_layout.setSpacing(16)
        column_layout.addWidget(self.title)
        column_layout.addWidget(self.subtitle)
        column_layout.addWidget(self.email_card)
        column_layout.addWidget(self.schedule_card)
        column_layout.addWidget(self.smtp_card)
        column_layout.addLayout(actions)
        column_layout.addStretch(1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 28)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignTop)
        layout.addWidget(column, 1, Qt.AlignTop)

        self.notice.connect(self._apply_notice)
        self._clock = QTimer(self)
        self._clock.setInterval(30_000)
        self._clock.timeout.connect(self._refresh_preview)
        self._clock.start()
        self.reload()
        QTimer.singleShot(0, self._fit_height)

    def _email_title(self):
        return tr("settings.email_title")

    def _schedule_title(self):
        return tr("settings.schedule_title")

    def _smtp_title(self):
        return tr("settings.smtp_title")

    def _card(self, icon_name, title_fn, rows):
        card = QFrame()
        card.setObjectName("panel")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setMinimumWidth(0)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, BLUE, 18))
        icon.setFixedSize(22, 22)
        title = QLabel(title_fn())
        title.setObjectName("panelTitle")
        card._title = title
        card._title_fn = title_fn
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(8)
        top.addWidget(icon)
        top.addWidget(title, 1)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        layout.addLayout(top)
        for row in rows:
            if hasattr(row, "setParent"):
                layout.addWidget(row) if not isinstance(row, (QFormLayout, QHBoxLayout)) else layout.addLayout(row)
            else:
                layout.addLayout(row)
        return card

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
        width = max(self.width(), 280)
        height = layout.heightForWidth(width) if layout.hasHeightForWidth() else 0
        if height < 1:
            height = layout.sizeHint().height()
        target = max(height, layout.minimumSize().height())
        if self.minimumHeight() != target:
            self.setMinimumHeight(target)

    def _fill_zones(self):
        current = self.zone.currentData() or report_timezone_name()
        self.zone.blockSignals(True)
        self.zone.clear()
        for name in timezone_names():
            self.zone.addItem(name, name)
        index = self.zone.findData(current)
        if index < 0:
            self.zone.addItem(current, current)
            index = self.zone.findData(current)
        self.zone.setCurrentIndex(max(index, 0))
        self.zone.blockSignals(False)

    def _selected_zone_name(self):
        typed = self.zone.currentText().strip()
        if typed and self.zone.findData(typed) >= 0:
            return typed
        return self.zone.currentData() or report_timezone_name()

    def _picker_when(self):
        qdt = self.when_edit.dateTime()
        date = qdt.date()
        clock = qdt.time()
        zone, _name = resolve_timezone(self._selected_zone_name())
        return datetime(
            date.year(),
            date.month(),
            date.day(),
            clock.hour(),
            clock.minute(),
            tzinfo=zone,
        )

    def _fill_modes(self):
        current = self.mode.currentData()
        self.mode.blockSignals(True)
        self.mode.clear()
        for mode in ("daily", "weekly", "monthly", "yearly", "custom"):
            self.mode.addItem(tr(f"settings.mode.{mode}"), mode)
        index = self.mode.findData(current or schedule_mode())
        self.mode.setCurrentIndex(max(index, 0))
        self.mode.blockSignals(False)

    def reload(self):
        self._loading = True
        mode = schedule_mode()
        cron = report_cron()
        address = report_recipient()
        self.email_edit.setText(address)
        self.current_email.setText(address or tr("settings.email_empty"))
        self.cron_edit.setText(cron)
        index = self.mode.findData(mode)
        self.mode.setCurrentIndex(max(index, 0))
        zone_index = self.zone.findData(report_timezone_name())
        if zone_index >= 0:
            self.zone.setCurrentIndex(zone_index)
        self.password_edit.clear()
        self.password_edit.setPlaceholderText(
            tr("settings.password_keep") if smtp_password() else tr("settings.password_ph")
        )
        upcoming = next_future_slot(cron, local_now())
        if upcoming is not None and mode != "custom":
            self.when_edit.setDateTime(_qdatetime(upcoming))
        elif self.when_edit.dateTime().isNull():
            self.when_edit.setDateTime(_qdatetime(local_now()))
        self._loading = False
        self._on_mode()
        self._refresh_smtp()

    def retranslate(self):
        self.title.setText(tr("nav.settings"))
        self.subtitle.setText(tr("settings.subtitle"))
        self.current_caption.setText(tr("settings.email_current"))
        self.email_help.setText(tr("settings.email_help"))
        self.email_edit.setPlaceholderText(tr("report.prompt.email_ph"))
        self.email_label.setText(tr("report.prompt.email"))
        self.mode_label.setText(tr("settings.mode"))
        self.when_label.setText(tr("settings.when"))
        self.cron_label.setText(tr("settings.expression"))
        self.next_caption.setText(tr("settings.next"))
        self.zone_caption.setText(tr("settings.timezone"))
        self.zone_label.setText(tr("settings.timezone"))
        self.zone_help.setText(tr("settings.timezone_help"))
        self.password_label.setText(tr("settings.password"))
        self.password_help.setText(tr("settings.password_help"))
        self.password_edit.setPlaceholderText(
            tr("settings.password_keep") if smtp_password() else tr("settings.password_ph")
        )
        self.save_btn.setText(tr("settings.save"))
        self.test_btn.setText(" " + tr("settings.test"))
        for card in (self.email_card, self.schedule_card, self.smtp_card):
            card._title.setText(card._title_fn())
        address = report_recipient()
        if self.email_edit.text().strip() == address or not self.email_edit.text().strip():
            self.current_email.setText(address or tr("settings.email_empty"))
        self._fill_modes()
        self._fill_zones()
        self._refresh_preview()
        self._refresh_smtp()
        self._fit_height()

    def _on_mode(self, _index=0):
        custom = self.mode.currentData() == "custom"
        self._schedule_form.setRowVisible(self.when_edit, not custom)
        self._schedule_form.setRowVisible(self.cron_edit, custom)
        self._schedule_form.setRowVisible(self.cron_error, False)
        self.hint.setText(tr(f"settings.hint.{self.mode.currentData() or 'daily'}"))
        self._refresh_preview()
        self._fit_height()

    def _draft_cron(self):
        return cron_for_choice(self.mode.currentData(), self._picker_when(), self.cron_edit.text())

    def _refresh_preview(self):
        if self._loading:
            return
        zone, _name = resolve_timezone(self._selected_zone_name())
        now = datetime.now(zone)
        self.zone_value.setText(timezone_label(now))
        try:
            cron = self._draft_cron()
        except ReportError:
            self.expression.setText(tr("report.bad_cron"))
            self.next_value.setText(tr("settings.next_none"))
            return
        self.expression.setText(cron)
        upcoming = next_future_slot(cron, now)
        self.next_value.setText(format_local(upcoming) if upcoming is not None else tr("settings.next_none"))

    def _refresh_smtp(self):
        config = smtp_configuration()
        if config["password_configured"]:
            self.smtp_state.setText(tr("settings.smtp_ready"))
        else:
            self.smtp_state.setText(tr("settings.smtp_missing"))
        self.smtp_host.setText(
            f"{tr('settings.smtp_host')}: {config['host']}:{config['port']}"
        )
        self.smtp_account.setText(f"{tr('settings.smtp_account')}: {config['username']}")
        self.smtp_security.setText(f"{tr('settings.smtp_security')}: {config['security']}")

    def _save(self):
        self.email_error.hide()
        self.cron_error.hide()
        address = self.email_edit.text().strip()
        if address:
            try:
                validate_email(address)
            except ReportError as error:
                self.email_error.setText(str(error))
                self.email_error.show()
                return
        try:
            cron = self._draft_cron()
        except ReportError as error:
            self.cron_error.setText(str(error))
            self._schedule_form.setRowVisible(self.cron_error, True)
            self.cron_error.show()
            return
        try:
            save_report_settings(
                address,
                cron,
                self.mode.currentData(),
                timezone=self._selected_zone_name(),
                password=self.password_edit.text(),
            )
        except ReportError as error:
            self.email_error.setText(str(error))
            self.email_error.show()
            return
        self.reload()
        self._fit_height()
        self.notice.emit(tr("settings.saved"), "success")

    def _send_test(self):
        self.test_btn.setEnabled(False)
        self.test_status.setText(tr("settings.testing"))
        threading.Thread(target=self._test_worker, name="report-test", daemon=True).start()

    def _test_worker(self):
        try:
            recipient = send_test_email()
            self.notice.emit(tr("settings.test_ok", email=recipient), "success")
        except Exception as error:
            self.notice.emit(str(error), "error")
        finally:
            self.notice.emit("", "idle")

    def _apply_notice(self, text, level):
        if level == "idle":
            self.test_btn.setEnabled(True)
            return
        self.test_status.setText(text)
        self.test_status.setObjectName("fieldError" if level == "error" else "panelHint")
        restyle(self.test_status)
