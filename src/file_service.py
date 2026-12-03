import re
import shutil
import time
from pathlib import Path


def safe_filename(text):
    """Replace characters Windows doesn't allow in file names."""
    return re.sub(r'[\\/:*?"<>|]', "_", str(text)).strip() or "file"


def build_target_path(root, supplier_folder, invoice):
    """Scope format: /Supplier/Year/Month/InvoiceNumber_DD_MM_YYYY.pdf"""
    year, month, day = invoice["document_date"].split("-")
    filename = (
        f"{safe_filename(invoice['invoice_id'])}_{day}_{month}_{year}.pdf"
    )
    return Path(root) / safe_filename(supplier_folder) / year / month / filename


def move_invoice(source_path, target_path):
    source = Path(source_path)
    original = Path(target_path)
    original.parent.mkdir(parents=True, exist_ok=True)

    target = original
    counter = 1
    while target.exists():
        target = original.with_name(f"{original.stem}_{counter}{original.suffix}")
        counter += 1

    last_error = None
    for _ in range(8):
        try:
            shutil.move(str(source), str(target))
            return target
        except PermissionError as error:
            last_error = error
            time.sleep(0.25)
    # Windows can keep a brief lock after a failed PDF open — copy then remove.
    try:
        shutil.copy2(str(source), str(target))
        try:
            source.unlink()
        except OSError:
            pass
        return target
    except Exception as error:
        raise last_error or error


def move_to_others(source_path, others_root):
    """Send unreadable / non-invoice scans to the Others folder."""
    source = Path(source_path)
    others_root = Path(others_root)
    others_root.mkdir(parents=True, exist_ok=True)
    target = others_root / source.name
    return move_invoice(source, target)


def wait_until_ready(path, tries=20):
    """A scanner may still be writing the file. Wait until its size stops changing."""
    path = Path(path)
    last_size = -1
    for _ in range(tries):
        try:
            size = path.stat().st_size
        except FileNotFoundError:
            return False
        if size == last_size and size > 0:
            return True
        last_size = size
        time.sleep(0.5)
    return False
