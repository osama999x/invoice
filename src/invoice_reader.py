from qr_reader import read_qr
from qr_parser import parse_qr, to_invoice


def read_invoice(pdf_path):
    qr_text = read_qr(pdf_path)
    fields = parse_qr(qr_text)
    return to_invoice(fields)


if __name__ == "__main__":
    from qr_reader import QRNotFoundError
    from qr_parser import InvalidQRError
    from validator import validate_invoice, ValidationError

    files = [
        "samples/5BD4430098594EA5E06345BAA70A8BDA (1) (1).pdf",
        "samples/refeição .pdf",
    ]

    for path in files:
        try:
            invoice = read_invoice(path)
            validate_invoice(invoice)
            print("OK:", path)
            print(invoice)
        except (QRNotFoundError, InvalidQRError, ValidationError) as error:
            print("FAILED:", path, "->", error)