"""PDF page preview helpers for the UI (uses existing pymupdf dependency)."""

from pathlib import Path

import pymupdf
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage, QPixmap

from orientation import upright_page


def render_pdf_image(path, max_width=420, max_height=520):
    """Return a QImage of the first PDF page, or None if it cannot be rendered.

    QImage is safe to build off the UI thread. The image is a copy of the real
    page. This never draws placeholder invoice content.
    """
    path = Path(path)
    if not path.exists() or path.suffix.lower() != ".pdf":
        return None
    try:
        doc = pymupdf.open(path)
    except Exception:
        return None
    try:
        if doc.page_count < 1:
            return None
        page = doc[0]
        try:
            upright_page(page)
        except Exception:
            pass
        rect = page.rect
        if rect.width <= 0 or rect.height <= 0:
            return None
        scale = min(max_width / rect.width, max_height / rect.height, 2.0)
        matrix = pymupdf.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        image = QImage(
            pix.samples,
            pix.width,
            pix.height,
            pix.stride,
            QImage.Format.Format_RGB888,
        )
        return image.copy()
    except Exception:
        return None
    finally:
        doc.close()


def render_pdf_page(path, max_width=420, max_height=520):
    """Return a QPixmap of the first PDF page, or None if it cannot be rendered."""
    image = render_pdf_image(path, max_width=max_width, max_height=max_height)
    if image is None or image.isNull():
        return None
    return QPixmap.fromImage(image)


class PdfPreviewWorker(QObject):
    """Renders a real PDF page off the UI thread."""

    ready = Signal(int, QImage)

    def render(self, generation, path):
        image = None
        try:
            image = render_pdf_image(path, max_width=1000, max_height=1400)
        except Exception:
            image = None
        if image is None:
            image = QImage()
        self.ready.emit(int(generation), image)
