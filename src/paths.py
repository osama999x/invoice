import json
import sys
import threading
from pathlib import Path


APP_NAME = "POLICALÇO"
APP_TITLE = "POLICALÇO — Invoice Organization"
SETTINGS_FILE_NAME = "settings.json"


def application_root():
    """Folder that holds the app config (settings.json next to the exe/project)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


APP_ROOT = application_root()
SETTINGS_PATH = APP_ROOT / SETTINGS_FILE_NAME


def bundled_file(name):
    """A file shipped inside the app, such as the logo."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / name
    return Path(__file__).resolve().parent.parent / name


LOGO_PATH = bundled_file("logo.png")


def default_storage_root():
    """Default documents folder next to the app (easy for first run)."""
    return APP_ROOT.resolve()


def normalize_storage_root(value):
    return Path(str(value).strip().strip('"')).expanduser().resolve()


_settings_lock = threading.Lock()


def _read_settings():
    if not SETTINGS_PATH.exists():
        return {}
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_settings():
    """Saved settings, with language and storage_root normalized.

    Extra keys (report schedule, protected email) are preserved.
    """
    data = dict(_read_settings())
    language = data.get("language") if data.get("language") in ("en", "pt") else "en"
    root = data.get("storage_root") or str(default_storage_root())
    try:
        root = str(normalize_storage_root(root))
    except OSError:
        root = str(default_storage_root())
    data["language"] = language
    data["storage_root"] = root
    return data


def _write_settings(payload):
    try:
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError as error:
        from i18n import tr

        raise OSError(tr("err.save_settings", path=SETTINGS_PATH, error=error)) from error


def update_settings(changes):
    """Merge keys into settings.json without dropping unrelated values."""
    with _settings_lock:
        data = _read_settings()
        data.update(changes)
        if data.get("language") not in ("en", "pt"):
            data["language"] = "en"
        _write_settings(data)
    return load_settings()


def save_settings(storage_root):
    root = normalize_storage_root(storage_root)
    update_settings({"storage_root": str(root)})

    # Verify the file really contains the new path (detect write failures / locks).
    verified = load_settings()["storage_root"]
    if normalize_storage_root(verified) != root:
        from i18n import tr

        raise OSError(
            tr(
                "err.settings_mismatch",
                root=root,
                verified=verified,
                path=SETTINGS_PATH,
            )
        )
    return load_settings()


def save_language(language):
    if language not in ("en", "pt"):
        language = "en"
    return update_settings({"language": language})


def ensure_writable(folder):
    """Create folder and verify we can write files there."""
    folder = normalize_storage_root(folder)
    folder.mkdir(parents=True, exist_ok=True)
    probe = folder / ".policalco_write_test"
    try:
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
    except OSError as error:
        from i18n import tr

        raise OSError(tr("err.cannot_write", folder=folder, error=error)) from error
    return folder


def apply_storage_root(storage_root):
    """Point input / output / database at a chosen documents folder."""
    global ROOT, INPUT_FOLDER, OUTPUT_ROOT, OTHERS_FOLDER, DB_PATH
    ROOT = ensure_writable(storage_root)
    INPUT_FOLDER = ROOT / "input"
    OUTPUT_ROOT = ROOT / "output"
    OTHERS_FOLDER = OUTPUT_ROOT / "Others"
    DB_PATH = ROOT / "invoices.db"
    ensure_writable(INPUT_FOLDER)
    ensure_writable(OTHERS_FOLDER)
    return ROOT


def refresh_paths():
    settings = load_settings()
    return apply_storage_root(settings["storage_root"])


def current_storage_root():
    """Always prefer the saved setting, then fall back to the live ROOT."""
    try:
        return normalize_storage_root(load_settings()["storage_root"])
    except OSError:
        return Path(ROOT).resolve()


def set_storage_root(storage_root):
    root = apply_storage_root(storage_root)
    save_settings(root)
    # Re-apply from disk so memory always matches what was persisted.
    return refresh_paths()


def resolve_stored_path(path):
    """Resolve paths that may be relative to the documents folder."""
    stored = Path(path)
    if not stored.is_absolute():
        stored = ROOT / stored
    return stored


# Initialize from settings.json (or defaults next to the app).
refresh_paths()
