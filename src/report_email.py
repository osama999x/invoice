"""Period reports for the scheduled POLICALÇO email."""

import csv
import io
from datetime import datetime, timedelta
from html import escape
from zoneinfo import ZoneInfo

from database import list_report_invoices
from i18n import language, tr
from mailer import report_timezone, timezone_label
from ui.formatters import format_date, format_money

_ROW_LIMIT = 30
_STATUS_COLOR = {
    "processed": ("#15803D", "#E8F7EF"),
    "unknown_supplier": ("#193A9B", "#EEF2FF"),
    "others": ("#B45309", "#FFF7ED"),
    "duplicate": ("#718096", "#F3F4F6"),
    "error": ("#C51E32", "#FDECEC"),
    "pending": ("#193A9B", "#EEF2FF"),
}


def period_bounds(mode, when):
    """Inclusive arrival dates covered by this report.

    The date printed on the invoice is not used. Daily is that calendar day.
    Weekly runs from Monday through the report day. Monthly runs from the 1st
    through the report day. Yearly runs from 1 January through the report day.
    Custom includes every invoice that has arrived on or before the report day.
    """
    day = when.date()
    if mode == "weekly":
        start = day - timedelta(days=day.weekday())
        return start, day
    if mode == "monthly":
        return day.replace(day=1), day
    if mode == "yearly":
        return day.replace(month=1, day=1), day
    if mode == "custom":
        return None, day
    return day, day


def _arrived_on(value, zone):
    text = str(value or "")[:19]
    try:
        stamp = datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    return stamp.replace(tzinfo=ZoneInfo("UTC")).astimezone(zone).date()


def rows_in_period(rows, start, end, zone):
    """Invoices whose arrival day falls inside the report window."""
    chosen = []
    for row in rows:
        arrived = _arrived_on(row.get("created_at"), zone)
        if arrived is None or arrived > end:
            continue
        if start is not None and arrived < start:
            continue
        chosen.append(row)
    chosen.sort(key=lambda row: row.get("created_at") or "", reverse=True)
    return chosen


def _date_text(day):
    if day is None:
        return "—"
    return format_date(day.isoformat())


def period_label(mode, start, end):
    del mode
    if start is None or start == end:
        return _date_text(end if start is None else start)
    return f"{_date_text(start)} – {_date_text(end)}"


def _money(value):
    return format_money(value or 0)


def _supplier_rows(rows):
    """Processed invoices only, so supplier totals match the dashboard."""
    grouped = {}
    for row in rows:
        if row.get("status") != "processed":
            continue
        name = row.get("supplier") or row.get("pending_tax_id") or "—"
        bucket = grouped.setdefault(name, {"count": 0, "total": 0.0})
        bucket["count"] += 1
        bucket["total"] += float(row.get("total_incl_vat") or 0)
    return sorted(grouped.items(), key=lambda item: item[1]["total"], reverse=True)


def _csv_bytes(fieldnames, records):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue().encode("utf-8-sig")


def _arrived_label(row, zone):
    arrived = _arrived_on(row.get("created_at"), zone)
    if arrived is None:
        return "—"
    return format_date(arrived.isoformat())


def status_label(status):
    """Status word in the language selected in the app."""
    if not status:
        return ""
    key = f"status.{status}"
    label = tr(key)
    return status if label == key else label


def attachment_bytes(rows, zone):
    arrived = tr("report.col.date")
    invoice_date = tr("csv.invoice_date")
    supplier = tr("report.col.supplier")
    nif = tr("csv.nif")
    invoice = tr("report.col.number")
    total = tr("report.col.total")
    vat = tr("csv.vat")
    status = tr("report.col.status")
    invoices = _csv_bytes(
        [arrived, invoice_date, supplier, nif, invoice, total, vat, status],
        [
            {
                arrived: (
                    arrived_day.isoformat()
                    if (arrived_day := _arrived_on(row.get("created_at"), zone))
                    else ""
                ),
                invoice_date: row.get("invoice_date") or "",
                supplier: row.get("supplier") or "",
                nif: row.get("tax_id") or row.get("pending_tax_id") or "",
                invoice: row.get("invoice_id") or "",
                total: row.get("total_incl_vat") or 0,
                vat: row.get("total_vat") or 0,
                status: status_label(row.get("status")),
            }
            for row in rows
        ],
    )
    count = tr("report.col.invoices")
    suppliers = _csv_bytes(
        [supplier, count, total],
        [
            {supplier: name, count: info["count"], total: round(info["total"], 2)}
            for name, info in _supplier_rows(rows)
        ],
    )
    return suppliers, invoices


def _counts(rows):
    counts = {}
    incl = excl = vat = 0.0
    for row in rows:
        status = row.get("status") or ""
        counts[status] = counts.get(status, 0) + 1
        if status == "processed":
            incl += float(row.get("total_incl_vat") or 0)
            excl += float(row.get("total_excl_vat") or 0)
            vat += float(row.get("total_vat") or 0)
    return counts, round(incl, 2), round(excl, 2), round(vat, 2)


def _intro(mode, start, end, label):
    del label
    if start is None:
        return tr("report.intro.custom", period=_date_text(end))
    if start == end:
        return tr("report.intro.daily", period=_date_text(start))
    return tr(
        f"report.intro.{mode}",
        start=_date_text(start),
        end=_date_text(end),
    )


def render_plain(mode, when, start, end, rows, zone):
    label = period_label(mode, start, end)
    counts, incl, excl, vat = _counts(rows)
    lines = [
        "POLICALÇO",
        tr(f"report.kind.{mode}"),
        label,
        timezone_label(when),
        "",
        _intro(mode, start, end, label),
        "",
        f"{tr('status.processed')}: {counts.get('processed', 0)}",
        f"{tr('status.unknown_supplier')}: {counts.get('unknown_supplier', 0)}",
        f"{tr('status.others')}: {counts.get('others', 0)}",
        f"{tr('status.duplicate')}: {counts.get('duplicate', 0)}",
        f"{tr('report.col.total')}: {_money(incl)}",
        tr("report.vat_line", vat=_money(vat), excl=_money(excl)),
        tr("report.total_rule"),
        "",
        tr("report.section.suppliers"),
    ]
    suppliers = _supplier_rows(rows)
    if not suppliers:
        lines.append(tr("report.empty"))
    for name, info in suppliers:
        lines.append(f"{name} — {info['count']} — {_money(info['total'])}")
    lines.extend(["", tr("report.section.invoices")])
    if not rows:
        lines.append(tr("report.empty"))
    shown = rows[:_ROW_LIMIT]
    for row in shown:
        lines.append(
            " | ".join(
                [
                    _arrived_label(row, zone),
                    row.get("supplier") or "",
                    row.get("invoice_id") or "",
                    _money(row.get("total_incl_vat")),
                    status_label(row.get("status")),
                ]
            )
        )
    if len(rows) > len(shown):
        lines.extend(["", tr("report.more", shown=len(shown), total=len(rows))])
    elif rows:
        lines.extend(["", tr("report.more", shown=len(rows), total=len(rows))])
    return "\n".join(lines)


def _cell(text, extra=""):
    return (
        f'<td style="padding:10px 12px;border-bottom:1px solid #E4E7F0;color:#202638;{extra}">'
        f"{escape(str(text))}</td>"
    )


def render_html(mode, when, start, end, rows, zone):
    label = period_label(mode, start, end)
    counts, incl, excl, vat = _counts(rows)
    kind = tr(f"report.kind.{mode}")
    tiles = (
        ("status.processed", counts.get("processed", 0)),
        ("status.unknown_supplier", counts.get("unknown_supplier", 0)),
        ("status.others", counts.get("others", 0)),
        ("status.duplicate", counts.get("duplicate", 0)),
    )
    tile_html = "".join(
        "<td style=\"width:25%;padding:6px;\">"
        "<div style=\"background:#F5F6FA;border-radius:10px;padding:12px 14px;\">"
        f"<div style=\"font-size:12px;color:#718096;\">{escape(tr(key))}</div>"
        f"<div style=\"font-size:22px;font-weight:700;color:#193A9B;\">{value}</div>"
        "</div></td>"
        for key, value in tiles
    )
    supplier_body = "".join(
        "<tr>"
        + _cell(name)
        + _cell(info["count"], "text-align:right;")
        + _cell(_money(info["total"]), "text-align:right;")
        + "</tr>"
        for name, info in _supplier_rows(rows)
    ) or f"<tr>{_cell(tr('report.empty'))}</tr>"
    shown = rows[:_ROW_LIMIT]
    invoice_body = "".join(
        "<tr>"
        + _cell(_arrived_label(row, zone))
        + _cell(row.get("supplier") or "—")
        + _cell(row.get("invoice_id") or "—")
        + _cell(_money(row.get("total_incl_vat")), "text-align:right;")
        + "<td style=\"padding:10px 12px;border-bottom:1px solid #E4E7F0;\">"
        + _pill(row.get("status"))
        + "</td></tr>"
        for row in shown
    ) or f"<tr>{_cell(tr('report.empty'))}</tr>"
    more = ""
    if rows:
        more = (
            "<p style=\"margin:12px 0 0;color:#718096;font-size:13px;\">"
            f"{escape(tr('report.more', shown=len(shown), total=len(rows)))}</p>"
        )
    return f"""<!DOCTYPE html>
<html lang="{escape(language())}"><body style="margin:0;padding:0;background:#F5F6FA;font-family:Segoe UI,Arial,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F5F6FA;padding:24px 12px;">
<tr><td align="center">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;background:#FFFFFF;border-radius:16px;overflow:hidden;">
<tr><td style="background:#193A9B;padding:22px 28px;">
<div style="color:#FFFFFF;font-size:13px;letter-spacing:0.08em;font-weight:700;">POLICALÇO</div>
<div style="color:#FFFFFF;font-size:24px;font-weight:700;margin-top:6px;">{escape(kind)}</div>
<div style="color:#D6DEF8;font-size:14px;margin-top:4px;">{escape(label)} · {escape(timezone_label(when))}</div>
</td></tr>
<tr><td style="padding:22px 28px 8px;color:#202638;font-size:15px;line-height:1.5;">
{escape(_intro(mode, start, end, label))}
</td></tr>
<tr><td style="padding:8px 22px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{'<tr>' + tile_html + '</tr>'}</table>
</td></tr>
<tr><td style="padding:8px 28px 18px;">
<div style="font-size:13px;color:#718096;">{escape(tr('report.col.total'))}</div>
<div style="font-size:28px;font-weight:700;color:#202638;">{escape(_money(incl))}</div>
<div style="font-size:13px;color:#718096;margin-top:2px;">{escape(tr('report.vat_line', vat=_money(vat), excl=_money(excl)))}</div>
<div style="font-size:12px;color:#718096;margin-top:6px;">{escape(tr('report.total_rule'))}</div>
</td></tr>
<tr><td style="padding:0 28px 8px;font-size:16px;font-weight:700;color:#202638;">{escape(tr('report.section.suppliers'))}</td></tr>
<tr><td style="padding:0 28px 18px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
<tr>
{_cell(tr('report.col.supplier'), 'font-size:12px;color:#718096;font-weight:700;')}
{_cell(tr('report.col.invoices'), 'font-size:12px;color:#718096;font-weight:700;text-align:right;')}
{_cell(tr('report.col.total'), 'font-size:12px;color:#718096;font-weight:700;text-align:right;')}
</tr>
{supplier_body}
</table>
</td></tr>
<tr><td style="padding:0 28px 8px;font-size:16px;font-weight:700;color:#202638;">{escape(tr('report.section.invoices'))}</td></tr>
<tr><td style="padding:0 28px 24px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
<tr>
{_cell(tr('report.col.date'), 'font-size:12px;color:#718096;font-weight:700;')}
{_cell(tr('report.col.supplier'), 'font-size:12px;color:#718096;font-weight:700;')}
{_cell(tr('report.col.number'), 'font-size:12px;color:#718096;font-weight:700;')}
{_cell(tr('report.col.total'), 'font-size:12px;color:#718096;font-weight:700;text-align:right;')}
{_cell(tr('report.col.status'), 'font-size:12px;color:#718096;font-weight:700;')}
</tr>
{invoice_body}
</table>
{more}
</td></tr>
<tr><td style="background:#F5F6FA;padding:14px 28px;color:#718096;font-size:12px;">{escape(tr('report.footer'))}</td></tr>
</table>
</td></tr></table>
</body></html>"""


def _pill(status):
    color, background = _STATUS_COLOR.get(status, ("#718096", "#F3F4F6"))
    label = status_label(status) or "—"
    return (
        f'<span style="display:inline-block;padding:3px 8px;border-radius:999px;'
        f'background:{background};color:{color};font-size:12px;font-weight:700;">{escape(label)}</span>'
    )


def collect_report(when, mode):
    start, end = period_bounds(mode, when)
    zone = report_timezone()
    rows = rows_in_period(list_report_invoices(), start, end, zone)
    return {
        "mode": mode,
        "start": start,
        "end": end,
        "label": period_label(mode, start, end),
        "rows": rows,
        "plain": render_plain(mode, when, start, end, rows, zone),
        "html": render_html(mode, when, start, end, rows, zone),
        "attachments": attachment_bytes(rows, zone),
    }
