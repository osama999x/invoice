import json
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ.pop("POLICALCO_SMTP_PASSWORD", None)
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from PySide6.QtWidgets import QApplication

import paths
from mailer import (
    cron_for_choice,
    format_local,
    local_now,
    open_secret,
    report_timezone_name,
    resolve_timezone,
    save_report_settings,
    seal_secret,
    smtp_password,
)
from ui.settings_page import SettingsPage

app = QApplication([])
real = Path(paths.SETTINGS_PATH)
before = real.read_text(encoding="utf-8")
failures = []


def check(name, ok, detail=""):
    print(("OK " if ok else "FAIL ") + name + (f" | {detail}" if detail else ""))
    if not ok:
        failures.append(name)


zone, key = resolve_timezone("Europe/Lisbon")
now = datetime.now(zone)
picked = datetime(2026, 12, 3, 8, 0, tzinfo=zone)
check("daily stays 08:00", cron_for_choice("daily", picked) == "0 8 * * *", cron_for_choice("daily", picked))
check("label not pakistan", "Pakistan" not in format_local(picked), format_local(picked))
check("lisbon offset winter", format_local(picked).endswith("(UTC+00:00)"), format_local(picked))
utc, _name = resolve_timezone("UTC")
check("utc label", "UTC" in format_local(datetime(2026, 12, 3, 8, 0, tzinfo=utc)))
check("seal", open_secret(seal_secret("mailbox-secret")) == "mailbox-secret")

tmp = Path(r"D:\InvoiceAutomation\_tz_tmp")
tmp.mkdir(exist_ok=True)
paths.SETTINGS_PATH = tmp / "settings.json"
paths.SETTINGS_PATH.write_text(
    json.dumps({"storage_root": r"D:\InvoiceAutomation", "language": "en"}) + "\n",
    encoding="utf-8",
)
check("default zone", report_timezone_name() == "Europe/Lisbon", report_timezone_name())
page = SettingsPage()
page.zone.setCurrentIndex(page.zone.findData("UTC"))
page.when_edit.setDateTime(page.when_edit.dateTime())
page.email_edit.setText("owner@example.com")
page.password_edit.setText("mailbox-secret")
page.mode.setCurrentIndex(page.mode.findData("daily"))
# Force the visible clock to 09:30 and confirm the cron uses 9 30, not Pakistan.
from PySide6.QtCore import QDate, QTime, QDateTime

page.when_edit.setDateTime(QDateTime(QDate(2026, 6, 1), QTime(9, 30)))
check("picker cron", page._draft_cron() == "30 9 * * *", page._draft_cron())
check("picker zone", "UTC" in page.next_value.text() or page._selected_zone_name() == "UTC", page.next_value.text())
page._save()
saved = json.loads(paths.SETTINGS_PATH.read_text(encoding="utf-8"))
check("saved zone", saved.get("report_timezone") == "UTC")
check("password saved", smtp_password() == "mailbox-secret")
check("password not plaintext", "mailbox-secret" not in paths.SETTINGS_PATH.read_text(encoding="utf-8"))
page.password_edit.clear()
page.zone.setCurrentIndex(page.zone.findData("Europe/Lisbon"))
page._save()
check("password kept", smtp_password() == "mailbox-secret")
check("zone portugal", report_timezone_name() == "Europe/Lisbon" and "Pakistan" not in page.zone_value.text(), page.zone_value.text())
check("page scrolls", page.minimumHeight() > 700, str(page.minimumHeight()))
check("now not pakistan name", "Pakistan" not in format_local(local_now()), format_local(local_now()))

paths.SETTINGS_PATH = real
check("real untouched", real.read_text(encoding="utf-8") == before)
print("failures", len(failures))
if failures:
    raise SystemExit(1)
