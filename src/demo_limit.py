"""Preview cap for the client build.

Thirty invoices can be organized. After that, new invoices are refused.
The count is stored outside the invoice database, so closing the app or
deleting invoices.db does not start the allowance over.
"""

import hashlib
import hmac
import json
import os
from pathlib import Path

LIMIT = 30
_SECRET = b"policalco-client-preview-v1"


def remaining():
    return max(0, LIMIT - _used())


def can_process():
    return remaining() > 0


def consume():
    """Record one organized invoice. Returns False when the cap is already spent."""
    used = _used()
    if used >= LIMIT:
        return False
    _write(used + 1)
    return True


def _used():
    counts = []
    for path in _store_paths():
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            used = int(data.get("used", 0))
        except (OSError, ValueError, TypeError):
            return LIMIT
        seal = str(data.get("seal", "")) if isinstance(data, dict) else ""
        if not hmac.compare_digest(seal, _seal(used)):
            return LIMIT
        counts.append(max(0, used))
    if not counts:
        return 0
    return min(LIMIT, max(counts))


def _write(used):
    payload = json.dumps({"used": int(used), "seal": _seal(used)}, separators=(",", ":"))
    for path in _store_paths():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")


def _seal(used):
    return hmac.new(_SECRET, str(int(used)).encode("ascii"), hashlib.sha256).hexdigest()


def _store_paths():
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        local = str(Path.home() / "AppData" / "Local")
    return (
        Path(local) / "POLICALCO" / "preview.dat",
        Path.home() / "AppData" / "Roaming" / "POLICALCO" / "preview.dat",
    )
