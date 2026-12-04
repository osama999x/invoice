from pathlib import Path

from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from i18n import language, tr
from paths import LOGO_PATH, bundled_file
from ui.experience import (
    ActivityLog,
    DropZone,
    InvoicePreview,
    ProcessingQueue,
    StatusChip,
    ToastHost,
)
from ui.formatters import format_money
from ui.icons import blue_icon, icon_pixmap, muted_icon, red_icon, white_icon
from ui.motion import animate_number, motion_enabled
from ui.theme import BLUE, DUPLICATES, OTHERS, PROCESSED, RED

LOG_LIMIT = 300
ICON_PATH = bundled_file("logo_icon.png")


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


def brand_logo(max_width=180, max_height=44):
    label = QLabel()
    label.setObjectName("appLogo")
    if LOGO_PATH.exists():
        source = QPixmap(str(LOGO_PATH))
        dpr = max(label.devicePixelRatioF(), 1.0)
        scaled = source.scaled(
            int(max_width * dpr),
            int(max_height * dpr),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        scaled.setDevicePixelRatio(dpr)
        label.setPixmap(scaled)
    label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    return label


class FittingScrollArea(QScrollArea):
    """Scroll area that keeps content width matched to the viewport."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.verticalScrollBar().setSingleStep(24)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        child = self.widget()
        if child is not None:
            # Match the viewport width without forcing a minimum that clips the edges
            # when a scrollbar appears.
            child.setMinimumWidth(0)
            child.setMaximumWidth(self.viewport().width())


class StatCard(QFrame):
    def __init__(self, caption, accent, soft_bg, icon_name):
        super().__init__()
        self.setObjectName("statCard")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAttribute(Qt.WA_Hover, True)
        self.setMinimumHeight(92)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self._number = 0.0
        self._ready = False

        icon_wrap = QLabel()
        icon_wrap.setFixedSize(36, 36)
        icon_wrap.setAlignment(Qt.AlignCenter)
        icon_wrap.setStyleSheet(
            f"background: {soft_bg}; border-radius: 10px; border: none;"
        )
        icon_wrap.setPixmap(icon_pixmap(icon_name, accent, 16))

        self.caption_label = QLabel(caption)
        self.caption_label.setObjectName("statCaption")
        self.caption_label.setWordWrap(True)
        self.value_label = QLabel("0")
        self.value_label.setObjectName("statValue")

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(8)
        top.addWidget(self.caption_label)
        top.addStretch()
        top.addWidget(icon_wrap)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        layout.addLayout(top)
        layout.addStretch(1)
        layout.addWidget(self.value_label)

    def set_caption(self, text):
        self.caption_label.setText(text)

    def set_value(self, value, formatter=None):
        number = float(value or 0)
        formatter = formatter or (lambda amount: str(int(round(float(amount)))))
        start = 0.0 if not self._ready else self._number
        if not self._ready and not motion_enabled():
            start = number
        self._ready = True
        self._number = number
        animate_number(self.value_label, start, number, formatter)


class StatsRow(QWidget):
    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self.total = StatCard(tr("stats.total"), BLUE, "#EEF2FF", "files")
        self.processed = StatCard(tr("stats.processed"), PROCESSED, "#E8F7EF", "check-circle")
        self.unknown = StatCard(tr("stats.unknown"), RED, "#FDECEC", "user-x")
        self.others = StatCard(tr("stats.others"), OTHERS, "#F3F4F6", "inbox")
        self.duplicates = StatCard(tr("stats.duplicates"), DUPLICATES, "#FFF7ED", "copy")
        self.spent = StatCard(tr("stats.spent"), BLUE, "#EEF2FF", "banknote")

        self._cols = 0
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(12)
        self._grid.setVerticalSpacing(12)
        self._arrange(6)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        width = self.width()
        if width < 860:
            cols = 2
        elif width < 1280:
            cols = 3
        else:
            cols = 6
        self._arrange(cols)

    def _arrange(self, cols):
        if cols == self._cols:
            return
        self._cols = cols
        while self._grid.count():
            self._grid.takeAt(0)
        for index, card in enumerate(self.cards()):
            row, column = divmod(index, cols)
            self._grid.addWidget(card, row, column)
        for column in range(6):
            self._grid.setColumnStretch(column, 1 if column < cols else 0)

    def show_stats(self, stats):
        by_status = stats.get("by_status") or {}
        total = sum(by_status.values())
        self.total.set_value(total)
        self.processed.set_value(by_status.get("processed", 0))
        self.unknown.set_value(by_status.get("unknown_supplier", 0))
        self.others.set_value(by_status.get("others", 0))
        self.duplicates.set_value(by_status.get("duplicate", 0))
        self.spent.set_value(stats.get("total_incl_vat", 0) or 0, format_money)

    def cards(self):
        return (
            self.total,
            self.processed,
            self.unknown,
            self.others,
            self.duplicates,
            self.spent,
        )

    def retranslate(self):
        self.total.set_caption(tr("stats.total"))
        self.processed.set_caption(tr("stats.processed"))
        self.unknown.set_caption(tr("stats.unknown"))
        self.others.set_caption(tr("stats.others"))
        self.duplicates.set_caption(tr("stats.duplicates"))
        self.spent.set_caption(tr("stats.spent"))


class Sidebar(QFrame):
    dashboard_requested = Signal()
    suppliers_requested = Signal()
    storage_requested = Signal()
    export_requested = Signal()
    settings_requested = Signal()
    language_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(244)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self._watching = False

        logo = brand_logo(176, 42)
        self.brand = QLabel(tr("app.brand"))
        self.brand.setObjectName("sidebarBrand")
        self.brand.setWordWrap(True)

        self.btn_dashboard = self._nav("nav.dashboard", "layout-dashboard", True)
        self.btn_suppliers = self._nav("nav.suppliers", "users")
        self.btn_storage = self._nav("nav.storage", "hard-drive")
        self.btn_export = self._nav("nav.export", "download")
        self.btn_settings = self._nav("nav.settings", "settings")
        self._nav_buttons = (
            self.btn_dashboard,
            self.btn_suppliers,
            self.btn_storage,
            self.btn_export,
            self.btn_settings,
        )
        self._active_button = self.btn_dashboard

        self.btn_dashboard.clicked.connect(self.dashboard_requested.emit)
        self.btn_suppliers.clicked.connect(self.suppliers_requested.emit)
        self.btn_storage.clicked.connect(self.storage_requested.emit)
        self.btn_export.clicked.connect(self.export_requested.emit)
        self.btn_settings.clicked.connect(self.settings_requested.emit)

        nav = QVBoxLayout()
        nav.setContentsMargins(0, 0, 0, 0)
        nav.setSpacing(8)
        nav.addWidget(self.btn_dashboard)
        nav.addWidget(self.btn_suppliers)
        nav.addWidget(self.btn_storage)
        nav.addWidget(self.btn_export)
        nav.addWidget(self.btn_settings)

        self.watch_chip = StatusChip()

        footer = QFrame()
        footer.setObjectName("sidebarFooter")
        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(14, 16, 14, 16)
        footer_layout.setSpacing(10)
        self.footer_hint = QLabel(tr("watch.footer"))
        self.footer_hint.setObjectName("panelHint")
        self.footer_hint.setWordWrap(True)
        self.btn_en = self._lang_button("EN", "en")
        self.btn_pt = self._lang_button("PT", "pt")
        lang_row = QHBoxLayout()
        lang_row.setSpacing(6)
        lang_row.addWidget(self.btn_en)
        lang_row.addWidget(self.btn_pt)
        footer_layout.addWidget(self.footer_hint)
        footer_layout.addWidget(self.watch_chip)
        footer_layout.addLayout(lang_row)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 22, 18, 16)
        layout.setSpacing(14)
        layout.addWidget(logo)
        layout.addWidget(self.brand)
        layout.addSpacing(8)
        layout.addLayout(nav)
        layout.addStretch(1)
        layout.addWidget(footer)
        self._marker = QFrame(self)
        self._marker.setObjectName("navMarker")
        self._marker.setFixedSize(3, 22)
        self._marker.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._marker.hide()
        self._marker_anim = None
        self.set_watching(False)
        self._sync_language_buttons()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self._sync_marker)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_marker(animate=False)

    def _sync_marker(self, animate=True):
        button = self._active_button or self.btn_dashboard
        if button.height() < 4:
            return
        center = button.mapTo(self, button.rect().center())
        target = QPoint(8, int(center.y() - (self._marker.height() / 2)))
        if not self._marker.isVisible():
            start = target if not (animate and motion_enabled()) else QPoint(target.x(), target.y() - 10)
            self._marker.move(start)
            self._marker.show()
        self._marker.raise_()
        if animate and motion_enabled() and self._marker.pos() != target:
            if self._marker_anim is not None:
                self._marker_anim.stop()
            anim = QPropertyAnimation(self._marker, b"pos", self)
            anim.setDuration(220)
            anim.setStartValue(self._marker.pos())
            anim.setEndValue(target)
            anim.setEasingCurve(QEasingCurve.OutCubic)
            anim.start()
            self._marker_anim = anim
        else:
            if self._marker_anim is not None:
                self._marker_anim.stop()
            self._marker.move(target)

    def _nav(self, key, icon_name, active=False):
        button = QPushButton()
        button.setObjectName("navButton")
        button.setCursor(Qt.PointingHandCursor)
        button.setIcon(blue_icon(icon_name) if active else muted_icon(icon_name))
        button.setProperty("active", active)
        button.setProperty("labelKey", key)
        button.setProperty("iconName", icon_name)
        button.setText("  " + tr(key))
        return button

    def _lang_button(self, text, code):
        button = QPushButton(text)
        button.setObjectName("langButton")
        button.setCursor(Qt.PointingHandCursor)
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.clicked.connect(lambda _checked=False, chosen=code: self.language_requested.emit(chosen))
        return button

    def _sync_language_buttons(self):
        current = language()
        for code, button in (("en", self.btn_en), ("pt", self.btn_pt)):
            button.setProperty("active", current == code)
            restyle(button)

    def set_section(self, key):
        for button in self._nav_buttons:
            active = button.property("labelKey") == key
            button.setProperty("active", active)
            icon_name = button.property("iconName")
            button.setIcon(blue_icon(icon_name) if active else muted_icon(icon_name))
            restyle(button)
            if active:
                self._active_button = button
        self._sync_marker()

    def retranslate(self):
        self.brand.setText(tr("app.brand"))
        self.footer_hint.setText(tr("watch.footer"))
        for button in self._nav_buttons:
            button.setText("  " + tr(button.property("labelKey")))
        self.set_watching(self._watching)
        self._sync_language_buttons()

    def set_watching(self, watching):
        self._watching = watching
        word = tr("watch.watching") if watching else tr("watch.paused")
        self.watch_chip.set_live(watching, word)


class TopBar(QWidget):
    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self._root = None
        self.title = QLabel(tr("nav.dashboard"))
        self.title.setObjectName("pageTitle")
        self.subtitle = QLabel(tr("top.tagline"))
        self.subtitle.setObjectName("pageSubtitle")
        self.subtitle.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.subtitle.setWordWrap(True)

        titles = QVBoxLayout()
        titles.setContentsMargins(0, 0, 0, 0)
        titles.setSpacing(4)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)

        self.busy = QLabel(tr("top.processing"))
        self.busy.setObjectName("statusBusy")
        self.busy.setAlignment(Qt.AlignCenter)
        self.busy.setVisible(False)
        self.busy_bar = QProgressBar()
        self.busy_bar.setObjectName("busyBar")
        self.busy_bar.setTextVisible(False)
        self.busy_bar.setFixedHeight(4)
        self.busy_bar.hide()

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)
        row.addLayout(titles, 1)
        row.addWidget(self.busy, 0, Qt.AlignVCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addLayout(row)
        layout.addWidget(self.busy_bar)

    def set_storage_path(self, root):
        self._root = root
        self.subtitle.setText(tr("top.documents", root=root))
        self.subtitle.setToolTip(str(root))

    def set_busy(self, busy):
        self.busy.setVisible(busy)
        self.busy_bar.setVisible(busy)
        if not busy:
            return
        if motion_enabled():
            self.busy_bar.setRange(0, 0)
        else:
            self.busy_bar.setRange(0, 1)
            self.busy_bar.setValue(1)

    def retranslate(self):
        self.title.setText(tr("nav.dashboard"))
        self.busy.setText(tr("top.processing"))
        if self._root is not None:
            self.set_storage_path(self._root)
        else:
            self.subtitle.setText(tr("top.tagline"))


class WatchPanel(QFrame):
    toggle_requested = Signal()
    storage_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("watchPanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setMinimumHeight(64)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self._watching = False

        self.title_label = QLabel(tr("watch.title"))
        self.title_label.setObjectName("panelTitle")
        self._input_path = ""
        self.path_caption = QLabel(tr("watch.input_label"))
        self.path_caption.setObjectName("queueCaption")
        self.path_label = QLabel("")
        self.path_label.setObjectName("panelHint")
        self.path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.path_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.path_label.setMinimumWidth(0)
        self.path_label.setWordWrap(False)

        self.status = StatusChip()

        self.toggle = QPushButton(tr("watch.start"))
        self.toggle.setCursor(Qt.PointingHandCursor)
        self.toggle.setProperty("watching", False)
        self.toggle.setIcon(white_icon("play"))
        self.toggle.clicked.connect(self.toggle_requested.emit)

        self.storage_btn = QPushButton(" " + tr("nav.storage"))
        self.storage_btn.setCursor(Qt.PointingHandCursor)
        self.storage_btn.setIcon(muted_icon("folder"))
        self.storage_btn.clicked.connect(self.storage_requested.emit)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignVCenter)
        layout.addWidget(self.title_label, 0, Qt.AlignVCenter)
        layout.addWidget(self.status, 0, Qt.AlignVCenter)
        layout.addWidget(self.path_caption, 0, Qt.AlignVCenter)
        layout.addWidget(self.path_label, 1, Qt.AlignVCenter)
        layout.addWidget(self.toggle, 0, Qt.AlignVCenter)
        layout.addWidget(self.storage_btn, 0, Qt.AlignVCenter)
        self.set_watching(False)

    def set_input_path(self, path):
        self._input_path = str(path)
        self.path_label.setToolTip(f"{tr('watch.input_label')}\n{self._input_path}")
        self._elide_path()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide_path()

    def _elide_path(self):
        width = max(self.path_label.width() - 8, 48)
        self.path_label.setText(
            self.path_label.fontMetrics().elidedText(self._input_path, Qt.ElideMiddle, width)
        )

    def set_watching(self, watching):
        self._watching = watching
        self.setProperty("live", bool(watching))
        restyle(self)
        word = tr("watch.watching") if watching else tr("watch.paused")
        self.status.set_live(watching, word)
        self.toggle.setText(tr("watch.stop") if watching else tr("watch.start"))
        self.toggle.setProperty("watching", watching)
        self.toggle.setIcon(red_icon("square") if watching else white_icon("play"))
        restyle(self.toggle)

    def retranslate(self):
        self.title_label.setText(tr("watch.title"))
        self.path_caption.setText(tr("watch.input_label"))
        self.storage_btn.setText(" " + tr("nav.storage"))
        self.set_watching(self._watching)
        if self._input_path:
            self.set_input_path(self._input_path)


class AppHeader(TopBar):
    toggle_requested = Signal()
    settings_requested = Signal()

    def __init__(self):
        super().__init__()
        self.toggle = QPushButton()
        self.toggle.hide()
        self.settings = QPushButton()
        self.settings.hide()

    def set_watching(self, watching):
        return


def window_icon():
    for candidate in (ICON_PATH, LOGO_PATH):
        if candidate.exists():
            return QIcon(str(candidate))
    return QIcon()
