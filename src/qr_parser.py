from datetime import datetime

from i18n import tr


class InvalidQRError(Exception):
    """Raised when the QR data is missing fields or has bad values."""


def parse_qr(qr_text):
    fields = {}

    for part in str(qr_text).split("*"):
        part = part.strip()
        if not part:
            continue
        if ":" not in part:
            raise InvalidQRError(tr("err.bad_qr_field", part=part))
        key, value = part.split(":", 1)
        fields[key] = value

    if not fields:
        raise InvalidQRError(tr("err.qr_empty"))

    return fields


def to_invoice(fields):
    required = ["A", "B", "F", "G", "N", "O"]
    missing = [key for key in required if key not in fields]

    if missing:
        raise InvalidQRError(tr("err.qr_missing", missing=missing))

    date_raw = fields["F"]
    if len(date_raw) != 8 or not date_raw.isdigit():
        raise InvalidQRError(tr("err.bad_date", date=date_raw))
    try:
        datetime.strptime(date_raw, "%Y%m%d")
    except ValueError:
        raise InvalidQRError(tr("err.bad_date", date=date_raw))

    try:
        vat = float(fields["N"])
        total = float(fields["O"])
    except ValueError:
        raise InvalidQRError(tr("err.vat_number"))

    return {
        "issuer_tax_id": fields["A"],
        "client_tax_id": fields["B"],
        "invoice_id": fields["G"],
        "document_date": f"{date_raw[0:4]}-{date_raw[4:6]}-{date_raw[6:8]}",
        "vat": vat,
        "total": total,
        "total_excl_vat": round(total - vat, 2),
    }


if __name__ == "__main__":
    raw = "A:502604751*B:517714299*C:PT*D:FT*E:N*F:20260917*G:FT 202692/2722137*H:J66GX7G4-2722137*I1:PT*I7:13.02*I8:2.99*N:2.99*O:16.01*Q:0000*R:0"

    invoice = to_invoice(parse_qr(raw))
    print(invoice)

    # Bad QR: no "A" (supplier) and no "O" (total)
    bad_raw = "B:517714299*F:20260917*G:FT 1/1*N:2.99"

    try:
        to_invoice(parse_qr(bad_raw))
    except InvalidQRError as error:
        print("Caught error:", error)