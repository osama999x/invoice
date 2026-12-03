from i18n import tr


class ValidationError(Exception):
    """Raised when an invoice fails a business rule."""


CLIENT_TAX_ID = "517714299"


def validate_invoice(invoice):
    if invoice["client_tax_id"] != CLIENT_TAX_ID:
        raise ValidationError(tr("err.other_client", tax=invoice["client_tax_id"]))

    if invoice["total"] <= 0:
        raise ValidationError(tr("err.total_positive"))

    if invoice["vat"] < 0 or invoice["vat"] > invoice["total"]:
        raise ValidationError(tr("err.vat"))