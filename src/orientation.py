"""Turn scanned invoice pages upright using the Portuguese QR code.

The QR stays readable when a page is rotated, and its corner order shows
which way is up. Pages with no QR are left unchanged.
"""

import math
from pathlib import Path

import cv2
import numpy as np
import pymupdf


def _correction(angle):
    """Clockwise degrees to add so the QR top points to the top of the page."""
    turned = (angle + 180) % 360 - 180
    if -45 <= turned < 45:
        return 0
    if 45 <= turned < 135:
        return 270
    if turned >= 135 or turned < -135:
        return 180
    return 90


def _qr_up_angle(gray):
    for detector in (cv2.QRCodeDetector(), cv2.QRCodeDetectorAruco()):
        text, points, _ = detector.detectAndDecode(gray)
        if not text or points is None:
            continue
        corners = np.asarray(points, dtype=float).reshape(-1, 2)
        if len(corners) < 4:
            continue
        top = (corners[0] + corners[1]) / 2
        bottom = (corners[2] + corners[3]) / 2
        upward = top - bottom
        if abs(float(upward[0])) < 1e-3 and abs(float(upward[1])) < 1e-3:
            continue
        return math.degrees(math.atan2(float(upward[0]), float(-upward[1])))
    return None


def extra_rotation(page):
    """Degrees to add to this page so a detected QR is upright. 0 if none."""
    for dpi in (160, 220):
        pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
        gray = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
        angle = _qr_up_angle(gray)
        if angle is None:
            continue
        return _correction(angle)
    return 0


def upright_page(page):
    """Rotate this open page in memory. Does not save the file."""
    extra = extra_rotation(page)
    if extra:
        page.set_rotation((page.rotation + extra) % 360)
    return extra


def upright_pdf(path):
    """Persist upright rotation on a PDF. Returns True when a page changed."""
    path = Path(path)
    doc = pymupdf.open(path)
    changed = False
    try:
        for page in doc:
            if upright_page(page):
                changed = True
        if not changed:
            return False
        try:
            doc.saveIncr()
        except Exception:
            temporary = path.with_name(f"{path.stem}._upright{path.suffix}")
            doc.save(str(temporary), garbage=3, deflate=True)
            doc.close()
            doc = None
            temporary.replace(path)
    finally:
        if doc is not None:
            doc.close()
    return True
