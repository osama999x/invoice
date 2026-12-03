import cv2
import numpy as np
import pymupdf

from i18n import tr


class QRNotFoundError(Exception):
    """Raised when no QR code can be read from the PDF."""


def _image_variants(gray):
    """Yield different versions of the same image to help the detector."""
    yield gray

    # Pure black and white (Otsu picks the threshold automatically)
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    yield otsu

    # Blur first to remove scan speckles, then black and white
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, blurred_otsu = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    yield blurred_otsu


def read_qr(pdf_path):
    try:
        doc = pymupdf.open(pdf_path)
    except Exception as error:
        raise QRNotFoundError(tr("err.cannot_open_pdf", error=error)) from error

    try:
        # One pair of detectors for the whole file. Creating them per image
        # is slow once a folder of scans arrives at once.
        detectors = [cv2.QRCodeDetector(), cv2.QRCodeDetectorAruco()]
        for page in doc:
            for dpi in (300, 400, 600):
                pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
                gray = np.frombuffer(pix.samples, dtype=np.uint8)
                gray = gray.reshape(pix.height, pix.width)

                for image in _image_variants(gray):
                    for detector in detectors:
                        text, _, _ = detector.detectAndDecode(image)
                        if text:
                            return text
        raise QRNotFoundError(tr("err.no_qr"))
    finally:
        doc.close()