"""Crisp Lucide-style icons for the POLICALÇO UI (QtSvg)."""

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from ui.theme import BLUE, MUTED, RED, TEXT

# Simple stroke icons QtSvg renders reliably (24x24).
_SVGS = {
    "layout-dashboard": """
        <rect x="3" y="3" width="8" height="8" rx="1.5"/>
        <rect x="13" y="3" width="8" height="5" rx="1.5"/>
        <rect x="13" y="10" width="8" height="11" rx="1.5"/>
        <rect x="3" y="13" width="8" height="8" rx="1.5"/>
    """,
    "file-text": """
        <path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>
        <path d="M14 2v6h6"/>
        <line x1="9" y1="13" x2="15" y2="13"/>
        <line x1="9" y1="17" x2="15" y2="17"/>
        <line x1="9" y1="9" x2="11" y2="9"/>
    """,
    "users": """
        <circle cx="9" cy="8" r="3.5"/>
        <path d="M3 19c0-3 2.5-5 6-5s6 2 6 5"/>
        <circle cx="17" cy="9" r="2.5"/>
        <path d="M21 19c0-2.2-1.5-3.8-3.5-4.4"/>
    """,
    "hard-drive": """
        <rect x="3" y="5" width="18" height="14" rx="2"/>
        <line x1="3" y1="12" x2="21" y2="12"/>
        <circle cx="7" cy="16" r="1"/>
        <circle cx="11" cy="16" r="1"/>
    """,
    "download": """
        <path d="M12 3v12"/>
        <path d="M7 10l5 5 5-5"/>
        <path d="M5 19h14"/>
    """,
    "upload": """
        <path d="M12 15V3"/>
        <path d="M7 8l5-5 5 5"/>
        <path d="M5 19h14"/>
    """,
    "play": """
        <path d="M8 5l12 7-12 7V5z" fill="currentColor" stroke="none"/>
    """,
    "square": """
        <rect x="6" y="6" width="12" height="12" rx="1.5"/>
    """,
    "activity": """
        <polyline points="3 12 8 12 10.5 5 13.5 19 16 12 21 12"/>
    """,
    "search": """
        <circle cx="11" cy="11" r="6.5"/>
        <line x1="16.5" y1="16.5" x2="21" y2="21"/>
    """,
    "folder": """
        <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/>
    """,
    "check-circle": """
        <circle cx="12" cy="12" r="9"/>
        <path d="M8.5 12.5l2.5 2.5 5-5.5"/>
    """,
    "alert-circle": """
        <circle cx="12" cy="12" r="9"/>
        <line x1="12" y1="8" x2="12" y2="12.5"/>
        <circle cx="12" cy="16" r="0.9" fill="currentColor" stroke="none"/>
    """,
    "copy": """
        <rect x="9" y="9" width="11" height="11" rx="2"/>
        <path d="M6 15H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v1"/>
    """,
    "inbox": """
        <path d="M4 6h16v12H4z"/>
        <path d="M4 13h4l1.5 2h5L16 13h4"/>
    """,
    "banknote": """
        <rect x="3" y="6" width="18" height="12" rx="2"/>
        <circle cx="12" cy="12" r="2.5"/>
        <path d="M7 10v4"/>
        <path d="M17 10v4"/>
    """,
    "user-x": """
        <circle cx="9" cy="8" r="3.5"/>
        <path d="M3 19c0-3 2.5-5 6-5s6 2 6 5"/>
        <line x1="17" y1="9" x2="21" y2="13"/>
        <line x1="21" y1="9" x2="17" y2="13"/>
    """,
    "files": """
        <path d="M15 3H8a2 2 0 0 0-2 2v13"/>
        <rect x="8" y="5" width="11" height="15" rx="2"/>
        <line x1="11" y1="11" x2="16" y2="11"/>
        <line x1="11" y1="15" x2="16" y2="15"/>
    """,
    "clock": """
        <circle cx="12" cy="12" r="9"/>
        <polyline points="12 7 12 12 15.5 14"/>
    """,
    "eye": """
        <path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/>
        <circle cx="12" cy="12" r="2.5"/>
    """,
    "file-warning": """
        <path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>
        <path d="M14 2v6h6"/>
        <line x1="12" y1="12" x2="12" y2="16"/>
        <circle cx="12" cy="18.2" r="0.7" fill="currentColor" stroke="none"/>
    """,
    "x-circle": """
        <circle cx="12" cy="12" r="9"/>
        <line x1="9" y1="9" x2="15" y2="15"/>
        <line x1="15" y1="9" x2="9" y2="15"/>
    """,
    "settings": """
        <circle cx="12" cy="12" r="3"/>
        <path d="M12 3.5v2.2M12 18.3v2.2M3.5 12h2.2M18.3 12h2.2M5.8 5.8l1.6 1.6M16.6 16.6l1.6 1.6M18.2 5.8l-1.6 1.6M7.4 16.6l-1.6 1.6"/>
    """,
    "clock": """
        <circle cx="12" cy="12" r="9"/>
        <path d="M12 7v5l3 2"/>
    """,
    "mail": """
        <rect x="3" y="5" width="18" height="14" rx="2"/>
        <path d="M3 7l9 7 9-7"/>
    """,
    "check": """
        <path d="M5 12.5l4.5 4.5L19 7"/>
    """,
}


def _svg_xml(name, color, stroke_width=1.75):
    body = _SVGS[name]
    # Replace fill="currentColor" for dots that need fill
    body = body.replace('fill="currentColor"', f'fill="{color}"')
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"
     fill="none" stroke="{color}" stroke-width="{stroke_width}"
     stroke-linecap="round" stroke-linejoin="round">{body}</svg>"""


def _pixmap(name, color, size):
    if name not in _SVGS:
        name = "file-text"
    # Render at 2x for crisp Windows DPI, then let QIcon scale.
    pixel = max(int(size * 2), size)
    renderer = QSvgRenderer(QByteArray(_svg_xml(name, color).encode("utf-8")))
    pixmap = QPixmap(pixel, pixel)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(pixel / size)
    return pixmap


def icon(name, color=TEXT, size=18):
    return QIcon(_pixmap(name, color, size))


def tinted_icon(name, color, size=18):
    return icon(name, color=color, size=size)


def blue_icon(name, size=18):
    return icon(name, BLUE, size)


def red_icon(name, size=18):
    return icon(name, RED, size)


def muted_icon(name, size=18):
    return icon(name, MUTED, size)


def white_icon(name, size=18):
    return icon(name, "#FFFFFF", size)


def icon_pixmap(name, color, size=18):
    return _pixmap(name, color, size)
