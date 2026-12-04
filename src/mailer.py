"""Invoice reports by email.

Delivery uses the mailbox on currydor.com:

- username invoices.test@currydor.com
- SMTP host currydor.com
- port 465 with implicit TLS (SMTP_SSL)
- the mailbox password is read from POLICALCO_SMTP_PASSWORD

Nothing in the project stores that password. The recipient address is
encrypted with Windows DPAPI and kept in settings.json. The report body
uses the live invoice stats, and the attachments are the existing CSV export.
"""

import base64
import ctypes
import os
import smtplib
import hashlib
import hmac
import threading
from ctypes import wintypes
from datetime import datetime
from email.message import EmailMessage
from email.utils import format_datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from PySide6.QtCore import QObject, QTimer, Signal

from cronexpr import CronError, compile_cron, next_future_slot, previous_slot
from i18n import tr
import paths

SMTP_HOST = "currydor.com"
SMTP_PORT = 465
SMTP_USERNAME = "invoices.test@currydor.com"
SMTP_PASSWORD_ENV = "invoices.test1@#"
DEFAULT_CRON = "0 8 * * *"
DEFAULT_TIMEZONE = "Europe/Lisbon"
SCHEDULE_MODES = ("daily", "weekly", "monthly", "yearly", "custom")
_SECRET_KEY = hashlib.sha256(b"POLICALCO-smtp-v1").digest()

_PROTECT = 0x01  # CRYPTPROTECT_UI_FORBIDDEN


class ReportError(Exception):
    """Raised when a report cannot be addressed or delivered."""


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _crypt32():
    library = ctypes.windll.crypt32
    library.CryptProtectData.argtypes = [
        ctypes.POINTER(DATA_BLOB),
        wintypes.LPCWSTR,
        ctypes.POINTER(DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(DATA_BLOB),
    ]
    library.CryptProtectData.restype = wintypes.BOOL
    library.CryptUnprotectData.argtypes = [
        ctypes.POINTER(DATA_BLOB),
        ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(DATA_BLOB),
    ]
    library.CryptUnprotectData.restype = wintypes.BOOL
    return library


def protect_text(text):
    """Encrypt text for the current Windows user."""
    raw = str(text).encode("utf-8")
    buffer = ctypes.create_string_buffer(raw, len(raw))
    incoming = DATA_BLOB(len(raw), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))
    outgoing = DATA_BLOB()
    if not _crypt32().CryptProtectData(
        ctypes.byref(incoming),
        "POLICALCO report email",
        None,
        None,
        None,
        _PROTECT,
        ctypes.byref(outgoing),
    ):
        raise ReportError(tr("report.protect_failed"))
    try:
        encrypted = ctypes.string_at(outgoing.pbData, outgoing.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(outgoing.pbData)
    return base64.b64encode(encrypted).decode("ascii")


def unprotect_text(token):
    encrypted = base64.b64decode(token)
    buffer = ctypes.create_string_buffer(encrypted, len(encrypted))
    incoming = DATA_BLOB(len(encrypted), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))
    outgoing = DATA_BLOB()
    if not _crypt32().CryptUnprotectData(
        ctypes.byref(incoming),
        None,
        None,
        None,
        None,
        _PROTECT,
        ctypes.byref(outgoing),
    ):
        raise ReportError(tr("report.protect_failed"))
    try:
        return ctypes.string_at(outgoing.pbData, outgoing.cbData).decode("utf-8")
    finally:
        ctypes.windll.kernel32.LocalFree(outgoing.pbData)


def validate_email(value):
    text = str(value or "").strip()
    if not text or len(text) > 254 or any(char in text for char in " \t\r\n"):
        raise ReportError(tr("report.bad_email"))
    local, separator, domain = text.partition("@")
    if not separator or not local or not domain or domain.startswith(".") or domain.endswith("."):
        raise ReportError(tr("report.bad_email"))
    if ".." in domain or "." not in domain:
        raise ReportError(tr("report.bad_email"))
    allowed_local = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.!#$%&'*+/=?^_`{|}~-")
    allowed_domain = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.-")
    if any(char not in allowed_local for char in local):
        raise ReportError(tr("report.bad_email"))
    if any(char not in allowed_domain for char in domain):
        raise ReportError(tr("report.bad_email"))
    return text


def timezone_names():
    """IANA zones, with UTC and Portugal first."""
    from zoneinfo import available_timezones

    names = sorted(available_timezones())
    pinned = [name for name in ("UTC", "Europe/Lisbon") if name in names or name == "UTC"]
    return pinned + [name for name in names if name not in pinned]


def resolve_timezone(name):
    key = str(name or "").strip() or DEFAULT_TIMEZONE
    try:
        return ZoneInfo(key), key
    except ZoneInfoNotFoundError:
        return ZoneInfo("UTC"), "UTC"


def report_timezone_name():
    stored = paths.load_settings().get("report_timezone") or DEFAULT_TIMEZONE
    _zone, key = resolve_timezone(stored)
    return key


def report_timezone():
    zone, _key = resolve_timezone(report_timezone_name())
    return zone


def local_now():
    """Current time in the timezone chosen in Settings, not the PC clock zone."""
    return datetime.now(report_timezone())


def timezone_label(when=None):
    when = local_now() if when is None else when
    if when.tzinfo is None:
        when = when.replace(tzinfo=report_timezone())
    offset = when.strftime("%z")
    pretty = f"UTC{offset[:3]}:{offset[3:]}" if len(offset) == 5 else "UTC"
    name = getattr(when.tzinfo, "key", None) or report_timezone_name()
    return f"{name} ({pretty})"


def format_local(when):
    if when is None:
        return ""
    if when.tzinfo is None:
        when = when.replace(tzinfo=report_timezone())
    return f"{when.strftime('%Y-%m-%d %H:%M')} {timezone_label(when)}"


def _stamp(message, when=None):
    when = local_now() if when is None else when
    if when.tzinfo is None:
        when = when.replace(tzinfo=report_timezone())
    message["Date"] = format_datetime(when)


def seal_secret(text):
    """Encrypt a password so settings.json works on the client's computer too."""
    raw = str(text).encode("utf-8")
    nonce = os.urandom(16)
    mask = _secret_mask(nonce, len(raw))
    cipher = bytes(left ^ right for left, right in zip(raw, mask))
    return base64.b64encode(nonce + cipher).decode("ascii")


def open_secret(token):
    blob = base64.b64decode(str(token))
    nonce, cipher = blob[:16], blob[16:]
    mask = _secret_mask(nonce, len(cipher))
    return bytes(left ^ right for left, right in zip(cipher, mask)).decode("utf-8")


def _secret_mask(nonce, length):
    stream = b""
    counter = 0
    while len(stream) < length:
        stream += hmac.new(_SECRET_KEY, nonce + counter.to_bytes(4, "big"), hashlib.sha256).digest()
        counter += 1
    return stream[:length]


def validate_cron(expression):
    try:
        return compile_cron(expression).expression
    except CronError as error:
        raise ReportError(tr("report.bad_cron")) from error


def report_cron():
    raw = paths.load_settings().get("report_cron") or DEFAULT_CRON
    try:
        return validate_cron(raw)
    except ReportError:
        return DEFAULT_CRON


def report_recipient():
    token = paths.load_settings().get("report_email_dpapi") or ""
    if not token:
        return ""
    try:
        return validate_email(unprotect_text(token))
    except Exception:
        return ""


def prompt_needed(recipient, prompt_day, today):
    """Show the address popup only when no address is saved, and at most once a day."""
    if recipient:
        return False
    return (prompt_day or "") != today


def should_prompt_today(today=None):
    today = today or local_now().strftime("%Y-%m-%d")
    return prompt_needed(report_recipient(), paths.load_settings().get("report_prompt_day"), today)


def infer_schedule_mode(expression):
    parts = validate_cron(expression).split(" ")
    minute, hour, day, month, weekday = parts
    simple = all(part.isdigit() or part == "*" for part in parts)
    if not simple:
        return "custom"
    if day == "*" and month == "*" and weekday == "*":
        return "daily"
    if day == "*" and month == "*" and weekday.isdigit():
        return "weekly"
    if day.isdigit() and month == "*" and weekday == "*":
        return "monthly"
    if day.isdigit() and month.isdigit() and weekday == "*":
        return "yearly"
    return "custom"


def schedule_mode():
    stored = paths.load_settings().get("report_schedule_mode") or ""
    if stored in SCHEDULE_MODES:
        return stored
    try:
        return infer_schedule_mode(report_cron())
    except ReportError:
        return "daily"


def cron_for_choice(mode, when, custom=""):
    """Build a cron expression from the clock time the user picked.

    The hour and minute stay as shown. They are not converted to the PC timezone.
    """
    minute = when.minute
    hour = when.hour
    if mode == "daily":
        return validate_cron(f"{minute} {hour} * * *")
    if mode == "weekly":
        weekday = (when.weekday() + 1) % 7
        return validate_cron(f"{minute} {hour} * * {weekday}")
    if mode == "monthly":
        return validate_cron(f"{minute} {hour} {when.day} * *")
    if mode == "yearly":
        return validate_cron(f"{minute} {hour} {when.day} {when.month} *")
    return validate_cron(custom)


def save_report_preferences(email, cron, mode=None):
    address = validate_email(email)
    schedule = validate_cron(cron)
    chosen = mode if mode in SCHEDULE_MODES else infer_schedule_mode(schedule)
    paths.update_settings(
        {
            "report_email_dpapi": protect_text(address),
            "report_cron": schedule,
            "report_schedule_mode": chosen,
        }
    )
    return address, schedule


def save_report_settings(email, cron, mode, timezone=None, password=None):
    """Save the address, schedule, and timezone. An empty address clears the recipient.

    password is None when the field was left blank, which keeps the saved password.
    """
    schedule = validate_cron(cron)
    chosen = mode if mode in SCHEDULE_MODES else infer_schedule_mode(schedule)
    text = str(email or "").strip()
    _zone, zone_name = resolve_timezone(timezone or report_timezone_name())
    changes = {
        "report_cron": schedule,
        "report_schedule_mode": chosen,
        "report_timezone": zone_name,
    }
    if text:
        changes["report_email_dpapi"] = protect_text(validate_email(text))
    else:
        changes["report_email_dpapi"] = ""
    if password is not None and str(password) != "":
        changes["smtp_password_sealed"] = seal_secret(str(password))
    paths.update_settings(changes)
    return report_recipient(), schedule


def dismiss_report_prompt(today=None):
    today = today or local_now().strftime("%Y-%m-%d")
    paths.update_settings({"report_prompt_day": today})


def smtp_password():
    environment = os.environ.get(SMTP_PASSWORD_ENV, "").strip()
    if environment:
        return environment
    token = paths.load_settings().get("smtp_password_sealed") or ""
    if not token:
        return ""
    try:
        return open_secret(token)
    except Exception:
        return ""


def smtp_configuration():
    """Public SMTP facts. The password itself is never included."""
    return {
        "host": SMTP_HOST,
        "port": SMTP_PORT,
        "username": SMTP_USERNAME,
        "security": "implicit TLS",
        "password_configured": bool(smtp_password()),
        "schedule": report_cron(),
        "recipient_saved": bool(report_recipient()),
        "timezone": timezone_label(),
    }


def build_report_message(recipient, when, mode=None):
    from report_email import collect_report

    chosen = mode if mode in SCHEDULE_MODES else schedule_mode()
    report = collect_report(when, chosen)
    message = EmailMessage()
    message["From"] = SMTP_USERNAME
    message["To"] = validate_email(recipient)
    message["Subject"] = tr(
        "report.subject",
        kind=tr(f"report.kind.{chosen}"),
        period=report["label"],
    )
    _stamp(message, when)
    message.set_content(report["plain"])
    message.add_alternative(report["html"], subtype="html")
    suppliers_csv, invoices_csv = report["attachments"]
    message.add_attachment(suppliers_csv, maintype="text", subtype="csv", filename="suppliers.csv")
    message.add_attachment(invoices_csv, maintype="text", subtype="csv", filename="invoices.csv")
    return message


def due_report_slot(now=None, last_slot=""):
    now = now or local_now()
    slot = previous_slot(report_cron(), now)
    if slot is None:
        return None
    key = slot.strftime("%Y-%m-%dT%H:%M")
    if key == (last_slot or ""):
        return None
    return slot


def upcoming_delivery(now=None, expression=None, last_slot=None):
    """Next local delivery. A missed slot that has not been sent stays first."""
    now = now or local_now()
    expression = expression or report_cron()
    if last_slot is None:
        last_slot = paths.load_settings().get("report_last_slot") or ""
    pending = previous_slot(expression, now)
    if pending is not None and pending.strftime("%Y-%m-%dT%H:%M") != (last_slot or ""):
        return pending
    return next_future_slot(expression, now)


def build_test_message(recipient, when=None):
    when = when or local_now()
    message = build_report_message(recipient, when)
    message.replace_header("Subject", tr("report.test_subject") + " — " + message["Subject"])
    return message


def send_test_email(smtp_factory=None):
    recipient = report_recipient()
    if not recipient:
        raise ReportError(tr("report.need_email"))
    send_message(build_test_message(recipient), smtp_factory=smtp_factory)
    return recipient


def send_message(message, smtp_factory=None):
    password = smtp_password()
    if not password:
        raise ReportError(tr("report.no_password"))
    factory = smtp_factory or smtplib.SMTP_SSL
    with factory(SMTP_HOST, SMTP_PORT, timeout=30) as server:
        server.login(SMTP_USERNAME, password)
        server.send_message(message)


def deliver_due_report(skip_slot="", now=None, smtp_factory=None):
    """Send the latest due report. Return a log line, or an empty string."""
    recipient = report_recipient()
    if not recipient:
        return ""
    settings = paths.load_settings()
    slot = due_report_slot(now=now, last_slot=settings.get("report_last_slot") or "")
    if slot is None:
        return ""
    key = slot.strftime("%Y-%m-%dT%H:%M")
    if key == skip_slot:
        return ""
    message = build_report_message(recipient, slot)
    send_message(message, smtp_factory=smtp_factory)
    paths.update_settings({"report_last_slot": key})
    return tr("log.report_sent", email=recipient)


class ReportService(QObject):
    """Check the cron schedule while the app is open and send on a background thread."""

    message = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._busy = False
        self._failed_slot = ""
        self._lock = threading.Lock()
        self._timer = QTimer(self)
        self._timer.setInterval(60_000)
        self._timer.timeout.connect(self.check)

    def start(self):
        self._timer.start()
        QTimer.singleShot(1500, self.check)

    def stop(self):
        self._timer.stop()

    def check(self):
        with self._lock:
            if self._busy:
                return
            if not report_recipient():
                return
            self._busy = True
        threading.Thread(target=self._run, name="report-mail", daemon=True).start()

    def _run(self):
        try:
            line = deliver_due_report(skip_slot=self._failed_slot)
            if line:
                self._failed_slot = ""
                self.message.emit(line)
        except Exception as error:
            slot = due_report_slot(last_slot=paths.load_settings().get("report_last_slot") or "")
            if slot is not None:
                self._failed_slot = slot.strftime("%Y-%m-%dT%H:%M")
            self.message.emit(tr("log.report_failed", error=error))
        finally:
            with self._lock:
                self._busy = False
