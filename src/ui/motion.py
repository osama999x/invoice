"""Short, optional motion for the POLICALÇO desktop UI.

Animations stay around 150–250ms, use a smooth ease-out, and turn off when
Windows says window animations are disabled. Nothing here changes invoice data.
"""

import sys

from PySide6.QtCore import QEasingCurve, QEvent, QPropertyAnimation, QTimer, Qt, QVariantAnimation
from PySide6.QtWidgets import QApplication, QDialog, QGraphicsOpacityEffect, QWidget

_DURATION = 200
_CACHE = None


def prefers_reduced_motion():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    reduced = False
    if sys.platform == "win32":
        try:
            import ctypes

            # SPI_GETCLIENTAREAANIMATION: 0 means the user turned animations off.
            enabled = ctypes.c_int(1)
            ok = ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(enabled), 0)
            if ok:
                reduced = enabled.value == 0
        except Exception:
            reduced = False
    _CACHE = reduced
    return reduced


def motion_enabled():
    return not prefers_reduced_motion()


def schedule_fit(widget):
    """Coalesce height fitting so a window drag does not reflow on every pixel."""
    timer = getattr(widget, "_fit_timer", None)
    if timer is None:
        timer = QTimer(widget)
        timer.setSingleShot(True)
        timer.setInterval(40)
        timer.timeout.connect(widget._fit_height)
        widget._fit_timer = timer
    timer.start()


def rise_in(widget, duration=220):
    """Fade a page in and lift it a few pixels. Stays off when motion is reduced."""
    fade_in(widget, 0, min(duration, 200))
    if widget is None or not motion_enabled():
        return None
    margins = widget.contentsMargins()
    start = margins.top() + 14
    anim = QVariantAnimation(widget)
    anim.setStartValue(start)
    anim.setEndValue(margins.top())
    anim.setDuration(duration)
    anim.setEasingCurve(QEasingCurve.OutCubic)

    def _apply(value, margins=margins):
        try:
            widget.setContentsMargins(margins.left(), int(value), margins.right(), margins.bottom())
        except RuntimeError:
            pass

    anim.valueChanged.connect(_apply)
    anim.start()
    widget._rise_anim = anim
    return anim


def fade_in(widget, delay=0, duration=_DURATION):
    """Fade a widget in, then drop the effect so text stays sharp."""
    if widget is None or not motion_enabled():
        return None
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)

    def _clear():
        try:
            if widget.graphicsEffect() is effect:
                widget.setGraphicsEffect(None)
        except RuntimeError:
            pass

    anim.finished.connect(_clear)
    if delay:
        QTimer.singleShot(delay, anim.start)
    else:
        anim.start()
    widget._fade_anim = anim
    return anim


def animate_number(label, start, end, formatter, duration=220):
    end = float(end)
    start = float(start)
    if (not motion_enabled()) or abs(start - end) < 0.001:
        label.setText(formatter(end))
        return None
    anim = QVariantAnimation(label)
    anim.setStartValue(start)
    anim.setEndValue(end)
    anim.setDuration(duration)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.valueChanged.connect(lambda value: label.setText(formatter(value)))
    anim.start()
    label._number_anim = anim
    return anim


def play_dialog_entrance(dialog):
    if dialog is None or not motion_enabled():
        dialog.setWindowOpacity(1.0)
        return
    end = dialog.pos()
    dialog.move(end.x(), end.y() + 8)
    dialog.setWindowOpacity(0.0)
    move = QPropertyAnimation(dialog, b"pos", dialog)
    move.setDuration(200)
    move.setStartValue(dialog.pos())
    move.setEndValue(end)
    move.setEasingCurve(QEasingCurve.OutCubic)
    fade = QPropertyAnimation(dialog, b"windowOpacity", dialog)
    fade.setDuration(180)
    fade.setStartValue(0.0)
    fade.setEndValue(1.0)
    fade.setEasingCurve(QEasingCurve.OutCubic)
    move.start()
    fade.start()
    dialog._entrance_move = move
    dialog._entrance_fade = fade


class MotionDialog(QDialog):
    """Dialog with a short fade/slide and a dimmed parent window."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entered = False
        self._closing = False
        self._dim = None
        self._dim_host = None

    def showEvent(self, event):
        super().showEvent(event)
        self._fit_to_screen()
        self._ensure_dim()
        if not self._entered:
            self._entered = True
            play_dialog_entrance(self)

    def hideEvent(self, event):
        super().hideEvent(event)
        self._clear_dim()

    def accept(self):
        self._finish(QDialog.DialogCode.Accepted)

    def reject(self):
        self._finish(QDialog.DialogCode.Rejected)

    def done(self, code):
        self._clear_dim()
        super().done(code)

    def _finish(self, code):
        if self._closing:
            return
        self._closing = True
        if not motion_enabled():
            self.done(code)
            return
        anim = QPropertyAnimation(self, b"windowOpacity", self)
        anim.setDuration(150)
        anim.setStartValue(self.windowOpacity() or 1.0)
        anim.setEndValue(0.0)
        anim.setEasingCurve(QEasingCurve.InCubic)
        anim.finished.connect(lambda: self.done(code))
        anim.start()
        self._exit_anim = anim

    def _fit_to_screen(self):
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        avail = screen.availableGeometry().adjusted(12, 12, -12, -12)
        hint = self.sizeHint()
        width = min(max(self.width(), hint.width()), avail.width())
        height = min(max(self.height(), hint.height()), avail.height())
        self.resize(max(width, 320), max(height, 160))
        frame = self.frameGeometry()
        frame.moveCenter(avail.center())
        x = min(max(frame.left(), avail.left()), max(avail.left(), avail.right() - frame.width()))
        y = min(max(frame.top(), avail.top()), max(avail.top(), avail.bottom() - frame.height()))
        self.move(x, y)

    def _ensure_dim(self):
        if self._dim is not None:
            return
        parent = self.parentWidget()
        if parent is None:
            return
        host = parent.window()
        central = host.centralWidget() if host is not None else None
        if central is not None:
            host = central
        dim = QWidget(host)
        dim.setObjectName("modalDim")
        dim.setAttribute(Qt.WA_StyledBackground, True)
        dim.setStyleSheet("background-color: rgba(32, 38, 56, 64);")
        layout = host.layout()
        if layout is not None and layout.indexOf(dim) >= 0:
            layout.removeWidget(dim)
        dim.setGeometry(host.rect())
        dim.show()
        dim.raise_()
        if motion_enabled():
            fade_in(dim, 0, 160)
        self._dim = dim
        self._dim_host = host
        host.installEventFilter(self)

    def _clear_dim(self):
        if self._dim_host is not None:
            self._dim_host.removeEventFilter(self)
            self._dim_host = None
        if self._dim is not None:
            self._dim.hide()
            self._dim.deleteLater()
            self._dim = None

    def eventFilter(self, obj, event):
        if obj is self._dim_host and event.type() == QEvent.Resize and self._dim is not None:
            self._dim.setGeometry(self._dim_host.rect())
            self._dim.raise_()
        return False
