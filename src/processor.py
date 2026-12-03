from pathlib import Path

from qr_reader import QRNotFoundError
from qr_parser import InvalidQRError
from validator import validate_invoice, ValidationError
from invoice_reader import read_invoice
from database import (
    add_invoice,
    ensure_others_supplier,
    ensure_pending_supplier,
    find_processed_invoice,
    find_supplier,
    list_pending_for_tax_id,
    source_already_seen,
    update_invoice_filing,
    upsert_supplier,
)
from file_service import build_target_path, move_invoice, move_to_others, wait_until_ready
from i18n import tr
from orientation import upright_pdf
import demo_limit
import paths


def _file_processed(supplier, invoice, pdf_path):
    target = build_target_path(paths.OUTPUT_ROOT, supplier["folder_name"], invoice)
    final_path = move_invoice(pdf_path, target)
    add_invoice(supplier["id"], invoice, "processed", pdf_path, final_path)
    return {
        "status": "processed",
        "reason": "",
        "invoice": invoice,
        "supplier": supplier,
        "final_path": str(final_path),
    }


def process_invoice(pdf_path):
    """Process one PDF and return a dict describing what happened."""
    pdf_path = Path(pdf_path)
    if not demo_limit.can_process():
        return {
            "status": "demo_limit",
            "reason": tr("demo.reason", limit=demo_limit.LIMIT),
            "invoice": None,
        }
    try:
        upright_pdf(pdf_path)
    except Exception:
        pass

    try:
        invoice = read_invoice(pdf_path)
        validate_invoice(invoice)
    except (QRNotFoundError, InvalidQRError, ValidationError) as error:
        others = ensure_others_supplier()
        original = str(pdf_path.resolve())
        final_path = None
        if pdf_path.exists():
            final_path = move_to_others(pdf_path, paths.OTHERS_FOLDER)
        add_invoice(
            others["id"],
            {
                "invoice_id": Path(original).stem,
                "document_date": "",
                "vat": 0,
                "total": 0,
                "total_excl_vat": 0,
            },
            "others",
            original,
            final_path,
        )
        demo_limit.consume()
        return {
            "status": "others",
            "reason": str(error),
            "invoice": None,
            "final_path": str(final_path) if final_path else None,
        }

    supplier = find_supplier(invoice["issuer_tax_id"])
    if supplier is None or supplier["folder_name"] == "_pending":
        pending = ensure_pending_supplier(invoice["issuer_tax_id"])
        add_invoice(
            pending["id"],
            invoice,
            "unknown_supplier",
            pdf_path,
            pending_tax_id=invoice["issuer_tax_id"],
        )
        demo_limit.consume()
        return {
            "status": "unknown_supplier",
            "reason": tr("reason.unknown_supplier", tax=invoice["issuer_tax_id"]),
            "invoice": invoice,
        }

    existing = find_processed_invoice(supplier["id"], invoice["invoice_id"])
    if existing:
        add_invoice(supplier["id"], invoice, "duplicate", pdf_path)
        return {
            "status": "duplicate",
            "reason": tr("reason.already_filed", path=existing["final_path"]),
            "invoice": invoice,
        }

    result = _file_processed(supplier, invoice, pdf_path)
    demo_limit.consume()
    return result


def resolve_pending_for_supplier(tax_id, name, folder_name):
    """Register/update supplier, then file every pending invoice for that NIF."""
    supplier = upsert_supplier(tax_id, name, folder_name)
    pending = list_pending_for_tax_id(tax_id)
    results = []

    for row in pending:
        source = paths.resolve_stored_path(row["source_path"])
        invoice = {
            "invoice_id": row["invoice_id"],
            "document_date": row["invoice_date"],
            "vat": row["total_vat"],
            "total": row["total_incl_vat"],
            "total_excl_vat": row["total_excl_vat"],
        }
        if not row["invoice_date"]:
            results.append(tr("log.skipped_date", invoice=row["invoice_id"]))
            continue
        if not source.exists():
            results.append(tr("log.missing_file", invoice=row["invoice_id"], path=source))
            continue

        existing = find_processed_invoice(supplier["id"], invoice["invoice_id"])
        if existing:
            update_invoice_filing(
                row["id"], supplier["id"], "duplicate", existing.get("final_path")
            )
            results.append(tr("log.duplicate_invoice", invoice=invoice["invoice_id"]))
            continue

        target = build_target_path(paths.OUTPUT_ROOT, supplier["folder_name"], invoice)
        final_path = move_invoice(source, target)
        update_invoice_filing(row["id"], supplier["id"], "processed", final_path)
        results.append(
            tr("log.processed_invoice", invoice=invoice["invoice_id"], path=final_path)
        )

    return supplier, results


def handle_new_pdf(path):
    """Process one PDF. Return a log line, or None when the file was already recorded."""
    path = Path(path)
    if source_already_seen(path):
        return None
    if not wait_until_ready(path):
        return tr("log.not_ready", name=path.name)

    try:
        result = process_invoice(path)
    except Exception as error:
        return tr("log.crash", name=path.name, error=error)

    line = tr(
        "log.result",
        name=path.name,
        status=tr(f"status.{result['status']}"),
    )
    if result.get("reason"):
        line += f" ({result['reason']})"
    return line
