from datetime import datetime

from i18n import language


def format_date(value):
    try:
        parsed = datetime.strptime(str(value)[:10], "%Y-%m-%d")
    except ValueError:
        return str(value)
    if language() == "pt":
        return parsed.strftime("%d/%m/%Y")
    return parsed.strftime("%d %b %Y")


def format_money(value):
    amount = f"{float(value):,.2f}"
    if language() == "pt":
        amount = amount.replace(",", "X").replace(".", ",").replace("X", " ")
    else:
        amount = amount.replace(",", " ")
    return f"{amount} €"
