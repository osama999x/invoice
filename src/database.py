import csv
import sqlite3
from pathlib import Path

import paths

DEFAULT_SUPPLIERS = (
    ("502604751", "NOS Comunicações", "NOS"),
    ("507894944", "Topázio da Feira", "Topazio"),
)

OTHERS_TAX_ID = "__others__"


def get_connection():
    paths.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        return _connect()
    except sqlite3.OperationalError:
        # A failed open leaves the connection (and its traceback) holding the
        # sidecar files, so close first, then drop an empty WAL and retry.
        _clear_stale_wal()
        return _connect()


def _connect():
    conn = sqlite3.connect(str(paths.DB_PATH), timeout=10)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 5000")
        # WAL is nicer, but some drives (USB / synced / locked volumes) reject it.
        try:
            conn.execute("PRAGMA journal_mode = WAL")
        except sqlite3.OperationalError:
            conn.execute("PRAGMA journal_mode = DELETE")
    except sqlite3.OperationalError:
        conn.close()
        raise
    return conn


def _clear_stale_wal():
    """Drop a zero-length WAL and its index. Those files have no invoice pages."""
    wal = Path(str(paths.DB_PATH) + "-wal")
    shm = Path(str(paths.DB_PATH) + "-shm")
    try:
        if wal.exists() and wal.stat().st_size > 0:
            return
    except OSError:
        return
    for side in (wal, shm):
        try:
            side.unlink()
        except OSError:
            pass


def init_db():
    try:
        _open_and_migrate()
    except sqlite3.OperationalError:
        # Common on E: / USB when a previous run left a bad WAL behind.
        _clear_stale_wal()
        _open_and_migrate()


def _open_and_migrate():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tax_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                folder_name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER NOT NULL,
                invoice_id TEXT NOT NULL,
                invoice_date TEXT NOT NULL,
                total_vat REAL NOT NULL,
                total_incl_vat REAL NOT NULL,
                total_excl_vat REAL NOT NULL,
                status TEXT NOT NULL,
                source_path TEXT NOT NULL,
                final_path TEXT,
                pending_tax_id TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
            )
            """
        )
        cols = {row[1] for row in conn.execute("PRAGMA table_info(invoices)")}
        if "pending_tax_id" not in cols:
            conn.execute("ALTER TABLE invoices ADD COLUMN pending_tax_id TEXT")

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_invoices_lookup
            ON invoices (supplier_id, invoice_id, status)
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_invoices_source
            ON invoices (source_path)
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_invoices_pending
            ON invoices (pending_tax_id, status)
            """
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO suppliers (tax_id, name, folder_name)
            VALUES (?, ?, ?)
            """,
            DEFAULT_SUPPLIERS
            + ((OTHERS_TAX_ID, "Others", "Others"),),
        )


def add_supplier(tax_id, name, folder_name):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO suppliers (tax_id, name, folder_name) VALUES (?, ?, ?)",
            (tax_id, name, folder_name),
        )


def update_supplier(tax_id, name, folder_name):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE suppliers
            SET name = ?, folder_name = ?
            WHERE tax_id = ?
            """,
            (name, folder_name, tax_id),
        )


def upsert_supplier(tax_id, name, folder_name):
    existing = find_supplier(tax_id)
    if existing:
        update_supplier(tax_id, name, folder_name)
    else:
        add_supplier(tax_id, name, folder_name)
    return find_supplier(tax_id)


def ensure_pending_supplier(tax_id):
    """Placeholder supplier until the client registers the real name/folder."""
    existing = find_supplier(tax_id)
    if existing:
        return existing
    add_supplier(tax_id, f"Pending ({tax_id})", "_pending")
    return find_supplier(tax_id)


def ensure_others_supplier():
    existing = find_supplier(OTHERS_TAX_ID)
    if existing:
        return existing
    add_supplier(OTHERS_TAX_ID, "Others", "Others")
    return find_supplier(OTHERS_TAX_ID)


def find_supplier(tax_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM suppliers WHERE tax_id = ?", (tax_id,)
        ).fetchone()
    return dict(row) if row else None


def list_suppliers(include_system=False):
    with get_connection() as conn:
        if include_system:
            rows = conn.execute(
                "SELECT * FROM suppliers ORDER BY name COLLATE NOCASE"
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM suppliers
                WHERE tax_id != ?
                ORDER BY name COLLATE NOCASE
                """,
                (OTHERS_TAX_ID,),
            ).fetchall()
    return [dict(row) for row in rows]


def add_invoice(supplier_id, invoice, status, source_path, final_path=None, pending_tax_id=None):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO invoices (
                supplier_id, invoice_id, invoice_date,
                total_vat, total_incl_vat, total_excl_vat,
                status, source_path, final_path, pending_tax_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                supplier_id,
                invoice.get("invoice_id") or "",
                invoice.get("document_date") or "",
                float(invoice.get("vat") or 0),
                float(invoice.get("total") or 0),
                float(invoice.get("total_excl_vat") or 0),
                status,
                str(Path(source_path).resolve()),
                str(Path(final_path).resolve()) if final_path else None,
                pending_tax_id,
            ),
        )


def update_invoice_filing(invoice_db_id, supplier_id, status, final_path, clear_pending=True):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE invoices
            SET supplier_id = ?,
                status = ?,
                final_path = ?,
                pending_tax_id = CASE WHEN ? THEN NULL ELSE pending_tax_id END
            WHERE id = ?
            """,
            (
                supplier_id,
                status,
                str(Path(final_path).resolve()) if final_path else None,
                1 if clear_pending else 0,
                invoice_db_id,
            ),
        )


def find_processed_invoice(supplier_id, invoice_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM invoices
            WHERE supplier_id = ? AND invoice_id = ? AND status = 'processed'
            """,
            (supplier_id, invoice_id),
        ).fetchone()
    return dict(row) if row else None


def source_already_seen(path):
    resolved = Path(path).resolve()
    keys = {str(resolved)}
    try:
        keys.add(str(resolved.relative_to(paths.ROOT)))
    except ValueError:
        pass
    placeholders = ", ".join("?" for _ in keys)
    with get_connection() as conn:
        row = conn.execute(
            f"SELECT 1 FROM invoices WHERE source_path IN ({placeholders}) LIMIT 1",
            tuple(keys),
        ).fetchone()
    return row is not None


def list_pending_for_tax_id(tax_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT i.*
            FROM invoices i
            JOIN suppliers s ON s.id = i.supplier_id
            WHERE i.status = 'unknown_supplier'
              AND (i.pending_tax_id = ? OR s.tax_id = ?)
            ORDER BY i.id
            """,
            (tax_id, tax_id),
        ).fetchall()
    return [dict(row) for row in rows]


def list_invoices(search="", limit=500, status=""):
    sql = """
        SELECT i.id, i.invoice_date, s.name, s.tax_id, i.invoice_id,
               i.total_incl_vat, i.status, i.final_path, i.source_path,
               i.pending_tax_id
        FROM invoices i
        JOIN suppliers s ON s.id = i.supplier_id
    """
    params = []
    clauses = []
    search = search.strip()
    if search:
        escaped = (
            search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        )
        like = f"%{escaped}%"
        clauses.append(
            """(
                s.name LIKE ? ESCAPE '\\'
                OR i.invoice_id LIKE ? ESCAPE '\\'
                OR IFNULL(i.pending_tax_id, '') LIKE ? ESCAPE '\\'
                OR s.tax_id LIKE ? ESCAPE '\\'
            )"""
        )
        params.extend((like, like, like, like))
    if status:
        clauses.append("i.status = ?")
        params.append(status)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY i.id DESC LIMIT ?"
    params.append(int(limit))
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def get_invoice(invoice_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT i.*, s.tax_id, s.name AS supplier_name, s.folder_name
            FROM invoices i
            JOIN suppliers s ON s.id = i.supplier_id
            WHERE i.id = ?
            """,
            (invoice_id,),
        ).fetchone()
    return dict(row) if row else None


def list_report_invoices():
    """Every invoice row used to build a scheduled report."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT i.invoice_date, i.created_at, i.invoice_id,
                   i.total_incl_vat, i.total_excl_vat, i.total_vat,
                   i.status, s.name AS supplier, s.tax_id, i.pending_tax_id
            FROM invoices i
            JOIN suppliers s ON s.id = i.supplier_id
            ORDER BY i.invoice_date, i.id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_stats():
    with get_connection() as conn:
        counts = conn.execute(
            "SELECT status, COUNT(*) AS n FROM invoices GROUP BY status"
        ).fetchall()

        totals = conn.execute(
            """
            SELECT
                COALESCE(SUM(total_incl_vat), 0) AS incl_vat,
                COALESCE(SUM(total_excl_vat), 0) AS excl_vat
            FROM invoices
            WHERE status = 'processed'
            """
        ).fetchone()

        per_supplier = conn.execute(
            """
            SELECT s.name, COUNT(*) AS invoices,
                   ROUND(SUM(i.total_incl_vat), 2) AS spent
            FROM invoices i
            JOIN suppliers s ON s.id = i.supplier_id
            WHERE i.status = 'processed'
            GROUP BY s.id
            ORDER BY invoices DESC
            """
        ).fetchall()

    return {
        "by_status": {row["status"]: row["n"] for row in counts},
        "total_incl_vat": round(totals["incl_vat"], 2),
        "total_excl_vat": round(totals["excl_vat"], 2),
        "per_supplier": [dict(row) for row in per_supplier],
    }


def export_data(export_dir):
    """Write suppliers.csv and invoices.csv. Return the written paths."""
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)
    suppliers_path = export_dir / "suppliers.csv"
    invoices_path = export_dir / "invoices.csv"

    suppliers = list_suppliers(include_system=True)
    invoices = list_invoices(limit=100000)

    from i18n import tr
    from report_email import status_label

    nif = tr("csv.nif")
    name = tr("csv.name")
    folder = tr("csv.folder")
    created = tr("csv.created")
    with suppliers_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=[nif, name, folder, created])
        writer.writeheader()
        for row in suppliers:
            writer.writerow(
                {
                    nif: row["tax_id"],
                    name: row["name"],
                    folder: row["folder_name"],
                    created: row.get("created_at", ""),
                }
            )

    invoice_date = tr("csv.invoice_date")
    supplier = tr("report.col.supplier")
    invoice = tr("report.col.number")
    total = tr("report.col.total")
    status = tr("report.col.status")
    filed = tr("csv.filed")
    source = tr("csv.source")
    with invoices_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[invoice_date, supplier, nif, invoice, total, status, filed, source],
        )
        writer.writeheader()
        for row in invoices:
            writer.writerow(
                {
                    invoice_date: row.get("invoice_date", ""),
                    supplier: row.get("name", ""),
                    nif: row.get("tax_id") or row.get("pending_tax_id") or "",
                    invoice: row.get("invoice_id", ""),
                    total: row.get("total_incl_vat", ""),
                    status: status_label(row.get("status")),
                    filed: row.get("final_path") or "",
                    source: row.get("source_path") or "",
                }
            )

    return suppliers_path, invoices_path


if __name__ == "__main__":
    init_db()
    with get_connection() as conn:
        for row in conn.execute("SELECT tax_id, name FROM suppliers ORDER BY id"):
            print(row["tax_id"], row["name"])
