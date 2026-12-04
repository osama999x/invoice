"""Talks to the Nest license API. The invoice PDFs stay on this PC.

The server address is license.json next to the app:

    { "serverUrl": "http://YOUR_PUBLIC_IP:4000" }

An empty serverUrl keeps the local 30-invoice cap and does not call the server.
"""

import base64
import json
import os
import platform
import threading
import uuid
from pathlib import Path
from urllib import error, request

from cryptography.hazmat.primitives.serialization import load_pem_public_key

import paths

_PUBLIC_KEY = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAHdlVtSYz5otXouHjfooyrCHZfuj7AC7rrVRLC0natmc=
-----END PUBLIC KEY-----
"""

_lock = threading.Lock()
_state = {
    "allowed": True,
    "remaining": 30,
    "limit": 30,
    "reason": "",
}


def server_url():
    file_path = paths.APP_ROOT / "license.json"
    if file_path.exists():
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        url = str(data.get("serverUrl") or "").strip().rstrip("/")
        if url:
            return url
    return os.environ.get("POLICALCO_LICENSE_URL", "").strip().rstrip("/")


def using_server():
    return bool(server_url())


def install_id():
    folder = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "POLICALCO"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "install-id"
    if path.exists():
        current = path.read_text(encoding="utf-8").strip()
        if current:
            return current
    created = str(uuid.uuid4())
    path.write_text(created, encoding="utf-8")
    return created


def register_quiet():
    try:
        return register()
    except Exception:
        return None


def register():
    if not using_server():
        return None
    body = {
        "installId": install_id(),
        "computerName": os.environ.get("COMPUTERNAME") or platform.node() or "Windows PC",
        "osVersion": platform.platform()[:160],
    }
    return _post("/installs/register", body)


def refresh():
    if not using_server():
        return None
    decision = _signed("GET", f"/licenses/{install_id()}/status")
    _remember(decision)
    return decision


def take_slot():
    """Ask the server to count one invoice. Returns True when this invoice may be filed."""
    if not using_server():
        return True
    decision = _signed("POST", "/licenses/consume", {"installId": install_id()})
    _remember(decision)
    return bool(decision.get("allowed"))


def remaining():
    if not using_server():
        return None
    with _lock:
        return int(_state["remaining"])


def limit_total():
    if not using_server():
        return None
    with _lock:
        return int(_state["limit"])


def block_reason():
    with _lock:
        return str(_state["reason"] or "")


def _remember(decision):
    with _lock:
        _state["allowed"] = bool(decision.get("allowed"))
        _state["remaining"] = int(decision.get("remaining") or 0)
        _state["limit"] = int(decision.get("invoiceLimit") or 0)
        _state["reason"] = str(decision.get("reason") or "")


def _signed(method, path, body=None):
    response = _send(method, path, body)
    payload = _b64(response["payload"])
    signature = _b64(response["signature"])
    key = load_pem_public_key(_PUBLIC_KEY)
    key.verify(signature, payload)
    decision = json.loads(payload.decode("utf-8"))
    if decision.get("installId") != install_id():
        raise ValueError("License response was for a different PC")
    return decision


def _post(path, body):
    return _send("POST", path, body)


def _send(method, path, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = request.Request(
        server_url() + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with request.urlopen(req, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(detail or exc.reason) from exc


def _b64(value):
    text = str(value)
    text += "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text)
