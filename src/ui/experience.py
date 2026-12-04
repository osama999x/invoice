"""Interactive pieces of the POLICALÇO desktop UI.

These widgets only present existing application state. They do not process
invoices, change folders, or invent document content.
"""

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    Property,
    QPoint,
    QRectF,
    QSize,
    Qt,
    QThread,
    QTimer,
    Signal,
    QPropertyAnimation,
)
from PySide6.QtGui import QBrush, QColor, QIcon, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from i18n import tr
import allowance
from ui.icons import icon_pixmap
from ui.motion import animate_number, fade_in, motion_enabled
from ui.preview import PdfPreviewWorker
from ui.theme import BLUE, MUTED, RED, SUCCESS, TEXT, WARNING

LOG_LIMIT = 300


def restyle(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def local_pdfs(mime):
    if not mime.hasUrls():
        return []
    found = []
    for url in mime.urls():
        if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() == ".pdf":
            found.append(Path(url.toLocalFile()))
    return found


def _mix(start, end, amount):
    amount = max(0.0, min(1.0, float(amount)))
    left = QColor(start)
    right = QColor(end)
    return QColor(
        int(left.red() + (right.red() - left.red()) * amount),
        int(left.green() + (right.green() - left.green()) * amount),
        int(left.blue() + (right.blue() - left.blue()) * amount),
    )


def log_level(text):
    low = text.lower()
    if any(
        bit in low
        for bit in (
            "crash",
            "unexpected error",
            "erro inesperado",
            "could not",
            "não foi possível",
            "nao foi possivel",
            "missing",
            "em falta",
            "falha",
            "failed",
        )
    ):
        return "error"
    if any(
        bit in low
        for bit in (
            "duplicate",
            "duplicad",
            "unknown",
            "desconhec",
            "skipped",
            "ignorad",
            "already queued",
            "já está na fila",
            "already processed",
            "já foi processada",
            "not a pdf",
            "não é um pdf",
        )
    ):
        return "warning"
    if any(
        bit in low
        for bit in (
            "processed",
            "processad",
            "registered",
            "registado",
            "exported",
            "exportad",
            "saved",
            "guardad",
        )
    ):
        return "success"
    return "info"


class PulseDot(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(10, 10)
        self._live = False
        self._opacity = 1.0
        self._anim = QPropertyAnimation(self, b"pulse", self)
        self._anim.setDuration(1400)
        self._anim.setKeyValueAt(0.0, 1.0)
        self._anim.setKeyValueAt(0.5, 0.35)
        self._anim.setKeyValueAt(1.0, 1.0)
        self._anim.setLoopCount(-1)

    def _get_pulse(self):
        return self._opacity

    def _set_pulse(self, value):
        self._opacity = float(value)
        self.update()

    pulse = Property(float, _get_pulse, _set_pulse)

    def set_live(self, live):
        self._live = bool(live)
        if self._live and motion_enabled():
            if self._anim.state() != QAbstractAnimation.State.Running:
                self._anim.start()
        else:
            self._anim.stop()
            self._opacity = 1.0
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        color = QColor(SUCCESS if self._live else MUTED)
        color.setAlphaF(self._opacity if self._live else 1.0)
        painter.setPen(Qt.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(self.rect().adjusted(1, 1, -1, -1))
        painter.end()


class StatusChip(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statusIdle")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        self._live = False
        self.dot = PulseDot()
        self.label = QLabel()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 10, 3)
        layout.setSpacing(6)
        layout.addWidget(self.dot)
        layout.addWidget(self.label)
        self.set_live(False, "")

    def set_live(self, live, text):
        changed = bool(live) != self._live
        self._live = bool(live)
        self.setObjectName("statusLive" if self._live else "statusIdle")
        restyle(self)
        color = SUCCESS if self._live else MUTED
        self.label.setStyleSheet(
            f"background: transparent; border: none; font-weight: 650; font-size: 12px; color: {color};"
        )
        self.label.setText(text)
        self.dot.set_live(self._live)
        if changed:
            fade_in(self, 0, 180)


class DropSurface(QWidget):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(148)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self._dash = 0.0
        self._heat = 0.0
        self._hot = False
        self._busy = False
        self._locked = False
        self._dash_anim = None
        self._heat_anim = None

        self.icon = QLabel()
        self.icon.setFixedSize(56, 56)
        self.icon.setAlignment(Qt.AlignCenter)
        self.title = QLabel()
        self.title.setObjectName("dropTitle")
        self.title.setAlignment(Qt.AlignCenter)
        self.hint = QLabel()
        self.hint.setObjectName("dropHint")
        self.hint.setAlignment(Qt.AlignCenter)
        self.names = QLabel()
        self.names.setObjectName("dropFiles")
        self.names.setAlignment(Qt.AlignCenter)
        self.names.setWordWrap(True)
        self.names.hide()
        for widget in (self.icon, self.title, self.hint, self.names):
            widget.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(6)
        layout.addStretch(1)
        layout.addWidget(self.icon, 0, Qt.AlignHCenter)
        layout.addWidget(self.title)
        layout.addWidget(self.hint)
        layout.addWidget(self.names)
        layout.addStretch(1)
        self._sync_icon()
        self._sync_copy()

    def _dash_value(self):
        return self._dash

    def _set_dash(self, value):
        self._dash = float(value)
        self.update()

    def _heat_value(self):
        return self._heat

    def _set_heat(self, value):
        self._heat = float(value)
        self.update()

    dashOffset = Property(float, _dash_value, _set_dash)
    heat = Property(float, _heat_value, _set_heat)

    def set_hot(self, hot):
        self._hot = bool(hot)
        self._sync_icon()
        self._sync_copy()
        self._animate_heat(1.0 if self._hot else (0.35 if self.underMouse() else 0.0))
        self._set_dashing(self._hot)

    def set_busy(self, busy):
        self._busy = bool(busy)
        if not self._hot:
            self._sync_copy()

    def set_locked(self, locked):
        self._locked = bool(locked)
        self.setCursor(Qt.ArrowCursor if self._locked else Qt.PointingHandCursor)
        if not self._hot:
            self._sync_copy()

    def show_names(self, names):
        names = list(names or [])
        if not names:
            self.names.hide()
            self.names.setText("")
            return
        shown = names[:3]
        text = ", ".join(shown)
        extra = len(names) - len(shown)
        if extra > 0:
            text = f"{text}   {tr('drop.more', count=extra)}"
        self.names.setText(text)
        self.names.show()

    def retranslate(self):
        self._sync_copy()

    def _sync_copy(self):
        if self._locked and not self._hot and not self._busy:
            self.title.setText(tr("demo.stopped_title"))
            self.hint.setText(tr("demo.stopped_hint", limit=allowance.limit_total()))
            return
        if self._hot:
            self.title.setText(tr("drop.release"))
        elif self._busy:
            self.title.setText(tr("drop.processing"))
        else:
            self.title.setText(tr("drop.prompt"))
        self.hint.setText(tr("drop.browse"))

    def _sync_icon(self):
        if self._hot:
            self.icon.setStyleSheet("background: #193A9B; border-radius: 16px; border: none;")
            self.icon.setPixmap(icon_pixmap("upload", "#FFFFFF", 26))
        else:
            self.icon.setStyleSheet("background: #EEF2FF; border-radius: 16px; border: none;")
            self.icon.setPixmap(icon_pixmap("upload", BLUE, 26))

    def _animate_heat(self, target):
        if self._heat_anim is not None:
            self._heat_anim.stop()
        if not motion_enabled():
            self._heat = target
            self.update()
            return
        anim = QPropertyAnimation(self, b"heat", self)
        anim.setDuration(200)
        anim.setStartValue(self._heat)
        anim.setEndValue(target)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        self._heat_anim = anim

    def _set_dashing(self, on):
        if on and motion_enabled():
            if self._dash_anim is None:
                anim = QPropertyAnimation(self, b"dashOffset", self)
                anim.setDuration(900)
                anim.setStartValue(0.0)
                anim.setEndValue(18.0)
                anim.setLoopCount(-1)
                anim.setEasingCurve(QEasingCurve.Linear)
                self._dash_anim = anim
            if self._dash_anim.state() != QAbstractAnimation.State.Running:
                self._dash_anim.start()
            return
        if self._dash_anim is not None:
            self._dash_anim.stop()
        self._dash = 0.0
        self.update()

    def enterEvent(self, event):
        super().enterEvent(event)
        if not self._hot:
            self._animate_heat(0.35)

    def leaveEvent(self, event):
        super().leaveEvent(event)
        if not self._hot:
            self._animate_heat(0.0)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(1.0, 1.0, -1.5, -1.5)
        heat = max(0.0, min(1.0, self._heat))
        painter.setBrush(QBrush(_mix("#FFFFFF", "#EEF2FF", heat)))
        pen = QPen(_mix("#C5CAD6", BLUE, heat))
        pen.setWidthF(1.6)
        pen.setStyle(Qt.CustomDashLine)
        pen.setDashPattern([5, 4])
        pen.setDashOffset(self._dash)
        pen.setCapStyle(Qt.FlatCap)
        painter.setPen(pen)
        painter.drawRoundedRect(rect, 14, 14)
        painter.end()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and not self._locked:
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def dragEnterEvent(self, event):
        parent = self.parent()
        if parent is not None and hasattr(parent, "_drag_enter"):
            parent._drag_enter(event)
            return
        event.ignore()

    def dragMoveEvent(self, event):
        parent = self.parent()
        if parent is not None and hasattr(parent, "_drag_move"):
            parent._drag_move(event)
            return
        event.ignore()

    def dragLeaveEvent(self, event):
        parent = self.parent()
        if parent is not None and hasattr(parent, "_drag_leave"):
            parent._drag_leave(event)
            return
        event.accept()

    def dropEvent(self, event):
        parent = self.parent()
        if parent is not None and hasattr(parent, "_drop"):
            parent._drop(event)
            return
        event.ignore()


class DropZone(QFrame):
    files_dropped = Signal(list)
    browse_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("dropPanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAcceptDrops(True)
        self._busy = False
        self._preview_left = None
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._clear_timer = QTimer(self)
        self._clear_timer.setSingleShot(True)
        self._clear_timer.timeout.connect(self._clear_feedback)

        self.heading = QLabel(tr("drop.title"))
        self.heading.setObjectName("panelTitle")
        self.hint = QLabel(tr("drop.hint"))
        self.hint.setObjectName("panelHint")
        for label in (self.heading, self.hint):
            label.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.addWidget(self.heading)
        head.addStretch()
        head.addWidget(self.hint)

        self.surface = DropSurface()
        self.surface.clicked.connect(self.browse_requested.emit)

        self.feedback = QLabel()
        self.feedback.setObjectName("dropFeedback")
        self.feedback.setWordWrap(True)
        self.feedback.hide()

        self.progress = QProgressBar()
        self.progress.setObjectName("busyBar")
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        self.progress.hide()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        layout.addLayout(head)
        layout.addWidget(self.surface, 1)
        layout.addWidget(self.feedback)
        layout.addWidget(self.progress)

    def set_busy(self, busy):
        self._busy = bool(busy)
        self.surface.set_busy(self._busy)
        self.progress.setVisible(self._busy)
        if not self._busy:
            return
        if motion_enabled():
            self.progress.setRange(0, 0)
        else:
            self.progress.setRange(0, 1)
            self.progress.setValue(1)

    def show_files(self, names):
        self.surface.show_names(names)

    def show_feedback(self, level, text):
        self.feedback.setProperty("level", level)
        self.feedback.setText(text)
        restyle(self.feedback)
        self.feedback.show()
        fade_in(self.feedback, 0, 160)
        self._clear_timer.start(6000)

    def _clear_feedback(self):
        self.feedback.hide()
        self.feedback.setText("")
        if not self._busy:
            self.surface.show_names([])

    def retranslate(self):
        self.heading.setText(tr("drop.title"))
        self._apply_preview_copy()
        self.surface.retranslate()

    def set_preview(self, left, limit):
        self._preview_left = left
        self._preview_limit = limit
        self._apply_preview_copy()
        self.surface.set_locked(left <= 0)

    def _apply_preview_copy(self):
        if self._preview_left is None:
            self.hint.setText(tr("drop.hint"))
            return
        if self._preview_left <= 0:
            self.hint.setText(tr("demo.stopped_title"))
            return
        self.hint.setText(tr("demo.hint", left=self._preview_left, limit=self._preview_limit))

    def _drag_enter(self, event):
        if self.surface._locked:
            event.ignore()
            return
        if local_pdfs(event.mimeData()):
            event.acceptProposedAction()
            self.surface.set_hot(True)
        else:
            event.ignore()

    def _drag_move(self, event):
        if self.surface._locked:
            event.ignore()
            return
        if local_pdfs(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def _drag_leave(self, event):
        self.surface.set_hot(False)
        event.accept()

    def _drop(self, event):
        if self.surface._locked:
            self.surface.set_hot(False)
            event.ignore()
            return
        found = local_pdfs(event.mimeData())
        self.surface.set_hot(False)
        if not found:
            event.ignore()
            return
        self.files_dropped.emit(found)
        event.acceptProposedAction()

    def dragEnterEvent(self, event):
        self._drag_enter(event)

    def dragMoveEvent(self, event):
        self._drag_move(event)

    def dragLeaveEvent(self, event):
        self._drag_leave(event)

    def dropEvent(self, event):
        self._drop(event)


class InvoicePreview(QFrame):
    """Shows a real PDF page. Empty, loading and error states are explicit."""

    open_requested = Signal(str)
    _render_requested = Signal(int, str)

    def __init__(self):
        super().__init__()
        self.setObjectName("previewPanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setMinimumWidth(280)
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._generation = 0
        self._last_path = ""
        self._source = None
        self._status_key = "preview.idle"
        self._status_mode = "idle"
        self._pending_status = "preview.selected"
        self._file_placeholder = True

        self.heading = QLabel(tr("preview.title"))
        self.heading.setObjectName("panelTitle")
        self.status = QLabel(tr("preview.idle"))
        self.status.setObjectName("previewStatus")
        self.open_btn = QPushButton(tr("preview.open"))
        self.open_btn.setCursor(Qt.PointingHandCursor)
        self.open_btn.setIcon(self._open_icon())
        self.open_btn.clicked.connect(self._emit_open)
        self.open_btn.hide()
        self.file_label = QLabel(tr("preview.waiting"))
        self.file_label.setObjectName("previewFile")
        self.file_label.setWordWrap(True)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(8)
        head.addWidget(self.heading)
        head.addStretch()
        head.addWidget(self.status)
        head.addWidget(self.open_btn)

        self._stack = QStackedWidget()
        self._stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._empty_page = self._message_page("file-text", "preview.empty_title", "preview.empty_body")
        self._loading_page, self._loading_label, self._loading_bar = self._loading_page_build()
        self._error_page, self._error_title, self._error_body = self._error_page_build()
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(False)
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        self.image = QLabel()
        self.image.setObjectName("previewImage")
        self.image.setAlignment(Qt.AlignCenter)
        self._scroll.setWidget(self.image)
        self._stack.addWidget(self._empty_page)
        self._stack.addWidget(self._loading_page)
        self._stack.addWidget(self._scroll)
        self._stack.addWidget(self._error_page)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        layout.addLayout(head)
        layout.addWidget(self.file_label)
        layout.addWidget(self._stack, 1)
        self._apply_status()

        self._worker = PdfPreviewWorker()
        self._thread = QThread(self)
        self._worker.moveToThread(self._thread)
        self._render_requested.connect(self._worker.render)
        self._worker.ready.connect(self._on_image)
        self._smooth_timer = QTimer(self)
        self._smooth_timer.setSingleShot(True)
        self._smooth_timer.setInterval(70)
        self._smooth_timer.timeout.connect(lambda: self._fit_pixmap(smooth=True))
        self._thread.start()
        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self.shutdown)

    def _open_icon(self):
        return QIcon(icon_pixmap("eye", MUTED, 16))

    def _message_page(self, icon_name, title_key, body_key):
        page = QWidget()
        icon = QLabel()
        icon.setFixedSize(72, 72)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background: #EEF2FF; border-radius: 18px; border: none;")
        icon.setPixmap(icon_pixmap(icon_name, MUTED, 32))
        title = QLabel(tr(title_key))
        title.setObjectName("emptyTitle")
        title.setAlignment(Qt.AlignCenter)
        title.setWordWrap(True)
        body = QLabel(tr(body_key))
        body.setObjectName("emptyBody")
        body.setAlignment(Qt.AlignCenter)
        body.setWordWrap(True)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.addStretch(1)
        layout.addWidget(icon, 0, Qt.AlignHCenter)
        layout.addWidget(title)
        layout.addWidget(body)
        layout.addStretch(1)
        page._title = title
        page._body = body
        page._title_key = title_key
        page._body_key = body_key
        return page

    def _loading_page_build(self):
        page = QWidget()
        label = QLabel(tr("preview.loading"))
        label.setObjectName("emptyTitle")
        label.setAlignment(Qt.AlignCenter)
        bar = QProgressBar()
        bar.setObjectName("busyBar")
        bar.setTextVisible(False)
        bar.setFixedHeight(4)
        bar.setRange(0, 0)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 12, 24, 12)
        layout.addStretch(1)
        layout.addWidget(label)
        layout.addWidget(bar)
        layout.addStretch(1)
        return page, label, bar

    def _error_page_build(self):
        page = self._message_page("file-warning", "preview.error_title", "preview.error_body")
        return page, page._title, page._body

    def shutdown(self):
        if getattr(self, "_shut", False):
            return
        self._shut = True
        self._generation += 1
        thread = getattr(self, "_thread", None)
        if thread is not None and thread.isRunning():
            thread.quit()
            thread.wait(1500)

    def show_processing(self, path):
        path = Path(path) if path else None
        if not path:
            self._set_idle_keep_last()
            return
        self._begin_load(path, "preview.processing")

    def show_path(self, path, status_key="preview.selected"):
        path = Path(path) if path else None
        if not path or not path.exists():
            self.show_missing(path)
            return
        self._begin_load(path, status_key)

    def show_missing(self, path=None):
        self._generation += 1
        if not path:
            self._show_empty()
            return
        self._last_path = str(path)
        self._source = None
        self._file_placeholder = False
        self.file_label.setText(Path(path).name)
        self.file_label.setToolTip(str(path))
        self._status_key = "preview.error_title"
        self._status_mode = "error"
        self._stack.setCurrentWidget(self._error_page)
        self._apply_status()
        self._sync_open()

    def _begin_load(self, path, status_key):
        self._generation += 1
        self._last_path = str(path)
        self._pending_status = status_key
        self._file_placeholder = False
        self.file_label.setText(path.name)
        self.file_label.setToolTip(str(path))
        self._status_key = "preview.loading" if status_key != "preview.processing" else "preview.processing"
        self._status_mode = "busy"
        if motion_enabled():
            self._loading_bar.setRange(0, 0)
        else:
            self._loading_bar.setRange(0, 1)
            self._loading_bar.setValue(1)
        self._stack.setCurrentWidget(self._loading_page)
        self._apply_status()
        self._sync_open()
        self._render_requested.emit(self._generation, str(path))

    def _on_image(self, generation, image):
        if generation != self._generation:
            return
        if image is None or image.isNull():
            self._source = None
            self._status_key = "preview.error_title"
            self._status_mode = "error"
            self._stack.setCurrentWidget(self._error_page)
            self._apply_status()
            self._sync_open()
            return
        from PySide6.QtGui import QPixmap

        self._source = QPixmap.fromImage(image)
        key = self._pending_status or "preview.selected"
        self._status_key = key
        self._status_mode = "done" if key in ("preview.selected", "preview.done") else "busy"
        self._fit_pixmap()
        self._stack.setCurrentWidget(self._scroll)
        self._apply_status()
        self._sync_open()

    def _show_empty(self):
        self._last_path = ""
        self._source = None
        self._file_placeholder = True
        self._status_key = "preview.idle"
        self._status_mode = "idle"
        self.file_label.setText(tr("preview.waiting"))
        self.file_label.setToolTip("")
        self._stack.setCurrentWidget(self._empty_page)
        self._apply_status()
        self._sync_open()

    def _set_idle_keep_last(self):
        if self._last_path and self._source is not None and not self._source.isNull():
            self._status_key = "preview.done"
            self._status_mode = "done"
            self._file_placeholder = False
            self._stack.setCurrentWidget(self._scroll)
        elif self._last_path:
            self._file_placeholder = False
            self._pending_status = "preview.done"
        else:
            self._show_empty()
            return
        self._apply_status()
        self._sync_open()

    def _apply_status(self):
        self.status.setText(tr(self._status_key))
        for name in ("idle", "done", "error"):
            self.status.setProperty(name, self._status_mode == name)
        restyle(self.status)

    def _sync_open(self):
        self.open_btn.setVisible(bool(self._last_path))

    def _emit_open(self):
        if self._last_path:
            self.open_requested.emit(self._last_path)

    def _fit_pixmap(self, smooth=True):
        if self._source is None or self._source.isNull():
            return
        width = max(self._scroll.viewport().width() - 24, 160)
        mode = Qt.SmoothTransformation if smooth else Qt.FastTransformation
        scaled = self._source.scaledToWidth(width, mode)
        self.image.setPixmap(scaled)
        self.image.setFixedSize(max(self._scroll.viewport().width(), scaled.width()), scaled.height() + 16)

    def retranslate(self):
        self.heading.setText(tr("preview.title"))
        self.open_btn.setText(tr("preview.open"))
        self._loading_label.setText(tr("preview.loading"))
        self._empty_page._title.setText(tr(self._empty_page._title_key))
        self._empty_page._body.setText(tr(self._empty_page._body_key))
        self._error_title.setText(tr("preview.error_title"))
        self._error_body.setText(tr("preview.error_body"))
        self._apply_status()
        if self._file_placeholder:
            self.file_label.setText(tr("preview.waiting"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._stack.currentWidget() is self._scroll:
            self._fit_pixmap(smooth=False)
            timer = getattr(self, "_smooth_timer", None)
            if timer is not None:
                timer.start()


class LogRow(QFrame):
    def __init__(self, stamp, text, level):
        super().__init__()
        self.setObjectName("logRow")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setProperty("level", level)
        color = {"success": SUCCESS, "warning": WARNING, "error": RED}.get(level, MUTED)
        icon_name = {
            "success": "check-circle",
            "warning": "alert-circle",
            "error": "x-circle",
        }.get(level, "activity")
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, color, 15))
        icon.setFixedSize(18, 18)
        self.time = QLabel(stamp)
        self.time.setObjectName("logTime")
        self.time.setFixedWidth(62)
        self.text = QLabel(text)
        self.text.setObjectName("logText")
        self.text.setWordWrap(True)
        self.text.setToolTip(text)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(8)
        layout.addWidget(self.time, 0, Qt.AlignTop)
        layout.addWidget(icon, 0, Qt.AlignTop)
        layout.addWidget(self.text, 1)
        restyle(self)

    def set_row_width(self, width):
        self.text.setFixedWidth(max(int(width) - 120, 80))

    def sizeHint(self):
        text_width = self.text.width() if self.text.width() > 0 else 220
        text_h = self.text.heightForWidth(text_width)
        return QSize(text_width + 120, max(36, text_h + 14))


class ActivityLog(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("panel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setMinimumHeight(140)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        self.heading = QLabel(tr("activity.title"))
        self.heading.setObjectName("panelTitle")
        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.addWidget(self.heading)
        head.addStretch()

        self.list = QListWidget()
        self.list.setObjectName("activityList")
        self.list.setFrameShape(QFrame.NoFrame)
        self.list.setSpacing(4)
        self.list.setSelectionMode(QListWidget.NoSelection)
        self.list.setFocusPolicy(Qt.NoFocus)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.list.verticalScrollBar().setSingleStep(16)
        self.list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._reflow_timer = QTimer(self)
        self._reflow_timer.setSingleShot(True)
        self._reflow_timer.setInterval(40)
        self._reflow_timer.timeout.connect(self._reflow_rows)

        self.empty = QLabel(tr("activity.empty"))
        self.empty.setObjectName("emptyBody")
        self.empty.setWordWrap(True)
        self.empty.setAlignment(Qt.AlignCenter)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.empty)
        self.stack.addWidget(self.list)
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        layout.addLayout(head)
        layout.addWidget(self.stack, 1)

    def retranslate(self):
        self.heading.setText(tr("activity.title"))
        self.empty.setText(tr("activity.empty"))

    def append_line(self, text, level=None):
        stamp = datetime.now().strftime("%H:%M:%S")
        row = LogRow(stamp, text, level or log_level(text))
        width = max(self.list.viewport().width(), 280)
        row.set_row_width(width)
        item = QListWidgetItem()
        item.setSizeHint(row.sizeHint())
        self.list.addItem(item)
        self.list.setItemWidget(item, row)
        fade_in(row, 0, 180)
        self.stack.setCurrentWidget(self.list)
        self.list.scrollToBottom()
        extra = self.list.count() - LOG_LIMIT
        while extra > 0:
            self.list.takeItem(0)
            extra -= 1

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._reflow_timer.start()

    def _reflow_rows(self):
        width = self.list.viewport().width()
        if width < 40:
            return
        for index in range(self.list.count()):
            item = self.list.item(index)
            widget = self.list.itemWidget(item)
            if widget is None:
                continue
            widget.set_row_width(width)
            item.setSizeHint(widget.sizeHint())


class QueueMetric(QWidget):
    def __init__(self, caption, icon_name, color):
        super().__init__()
        self._number = None
        self._full = ""
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, color, 15))
        icon.setFixedSize(18, 18)
        self.caption = QLabel(caption)
        self.caption.setObjectName("queueCaption")
        self.caption.setWordWrap(True)
        self.value = QLabel("0")
        self.value.setObjectName("queueValue")
        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        head.addWidget(icon, 0, Qt.AlignTop)
        head.addWidget(self.caption, 1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(2)
        layout.addLayout(head)
        layout.addWidget(self.value)

    def set_caption(self, text):
        self.caption.setText(text)

    def set_number(self, number):
        number = int(number)
        start = self._number if self._number is not None else (0 if motion_enabled() else number)
        self._number = number
        animate_number(self.value, start if start is not None else number, number, lambda value: str(int(round(float(value)))))

    def set_text(self, text, tooltip="", idle=False):
        changed = text != self._full
        self._full = text
        self.value.setToolTip(tooltip or text)
        self.value.setProperty("idle", bool(idle))
        restyle(self.value)
        self._elide()
        if changed:
            fade_in(self.value, 0, 160)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._full:
            self._elide()

    def _elide(self):
        width = max(self.value.width(), 48)
        self.value.setText(self.value.fontMetrics().elidedText(self._full, Qt.ElideMiddle, width))


class ProcessingQueue(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("queuePanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self._last = None
        self.title = QLabel(tr("queue.title"))
        self.title.setObjectName("panelTitle")
        self.hint = QLabel(tr("queue.hint"))
        self.hint.setObjectName("panelHint")
        self.hint.setWordWrap(True)
        self.waiting = QueueMetric(tr("queue.waiting"), "clock", MUTED)
        self.current = QueueMetric(tr("queue.current"), "activity", BLUE)
        self.processed = QueueMetric(tr("queue.processed"), "check-circle", SUCCESS)
        self.unknown = QueueMetric(tr("queue.unknown"), "user-x", RED)
        self.duplicates = QueueMetric(tr("queue.duplicate"), "copy", WARNING)
        self.unreadable = QueueMetric(tr("queue.unreadable"), "file-warning", MUTED)
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        for metric in (
            self.waiting,
            self.current,
            self.processed,
            self.unknown,
            self.duplicates,
            self.unreadable,
        ):
            row.addWidget(metric, 1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        layout.addWidget(self.title)
        layout.addWidget(self.hint)
        layout.addLayout(row)
        self.current.set_text(tr("queue.idle"), idle=True)

    def show_state(self, snapshot, stats, current_path):
        self._last = (snapshot or {}, stats or {}, current_path or "")
        self._render()

    def _render(self):
        if not self._last:
            return
        snapshot, stats, current = self._last
        pending = [str(item) for item in snapshot.get("pending") or []]
        current = str(current or "")
        waiting = len([item for item in pending if item != current])
        self.waiting.set_number(waiting)
        if current:
            self.current.set_text(Path(current).name, tooltip=current, idle=False)
        else:
            self.current.set_text(tr("queue.idle"), idle=True)
        by_status = stats.get("by_status") or {}
        self.processed.set_number(by_status.get("processed", 0))
        self.unknown.set_number(by_status.get("unknown_supplier", 0))
        self.duplicates.set_number(by_status.get("duplicate", 0))
        self.unreadable.set_number(by_status.get("others", 0) + by_status.get("error", 0))

    def retranslate(self):
        self.title.setText(tr("queue.title"))
        self.hint.setText(tr("queue.hint"))
        self.waiting.set_caption(tr("queue.waiting"))
        self.current.set_caption(tr("queue.current"))
        self.processed.set_caption(tr("queue.processed"))
        self.unknown.set_caption(tr("queue.unknown"))
        self.duplicates.set_caption(tr("queue.duplicate"))
        self.unreadable.set_caption(tr("queue.unreadable"))
        self._render()


class _Toast(QFrame):
    dismissed = Signal()

    def __init__(self, text, level, parent=None):
        super().__init__(parent)
        self.setObjectName("toast")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setProperty("level", level if level in ("success", "warning", "error", "info") else "info")
        self._closing = False
        color = {"success": SUCCESS, "warning": WARNING, "error": RED}.get(level, BLUE)
        icon_name = {"success": "check-circle", "warning": "alert-circle", "error": "x-circle"}.get(level, "activity")
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, color, 18))
        icon.setFixedSize(22, 22)
        label = QLabel(text)
        label.setObjectName("toastText")
        label.setWordWrap(True)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)
        layout.addWidget(icon, 0, Qt.AlignTop)
        layout.addWidget(label, 1)
        restyle(self)

    def animate_in(self):
        if not motion_enabled():
            return
        end = self.pos()
        self.move(end.x() + 28, end.y())
        anim = QPropertyAnimation(self, b"pos", self)
        anim.setDuration(200)
        anim.setStartValue(self.pos())
        anim.setEndValue(end)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        self._in_anim = anim
        fade_in(self, 0, 180)

    def dismiss(self):
        if self._closing:
            return
        self._closing = True
        if not motion_enabled():
            self.dismissed.emit()
            return
        anim = QPropertyAnimation(self, b"pos", self)
        anim.setDuration(160)
        anim.setStartValue(self.pos())
        anim.setEndValue(QPoint(self.x() + 24, self.y()))
        anim.setEasingCurve(QEasingCurve.InCubic)
        anim.finished.connect(self.dismissed.emit)
        anim.start()
        self._out_anim = anim

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dismiss()
        super().mouseReleaseEvent(event)


class ToastHost(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self.hide()

    def show_toast(self, text, level="info"):
        toast = _Toast(text, level, self)
        toast.dismissed.connect(lambda toast=toast: self._remove(toast))
        self._items.append(toast)
        toast.show()
        self._layout()
        self.show()
        self.raise_()
        toast.animate_in()
        QTimer.singleShot(3600, toast.dismiss)

    def reposition(self):
        if self._items:
            self._layout()

    def _layout(self):
        parent = self.parentWidget()
        if parent is None:
            return
        width = min(380, max(240, parent.width() - 48))
        y = 0
        for toast in self._items:
            toast.setFixedWidth(width)
            toast.adjustSize()
            height = max(toast.sizeHint().height(), 44)
            toast.setGeometry(0, y, width, height)
            y += height + 8
        x = max(12, parent.width() - width - 20)
        self.setGeometry(x, 18, width, max(y, 1))
        self.raise_()

    def _remove(self, toast):
        if toast in self._items:
            self._items.remove(toast)
        toast.hide()
        toast.deleteLater()
        if not self._items:
            self.hide()
        else:
            self._layout()
