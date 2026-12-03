"""Full-page CSV export, matching the Settings page layout."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from i18n import tr
from ui.icons import icon_pixmap, white_icon
from ui.motion import schedule_fit
from ui.theme import BLUE


class ExportPage(QWidget):
    export_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("root")
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        self.title = QLabel(tr("export.title"))
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.title.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.subtitle = QLabel(tr("export.subtitle"))
        self.subtitle.setObjectName("pageSubtitle")
        self.subtitle.setWordWrap(True)
        self.subtitle.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.subtitle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        self.suppliers_card = self._card("users", "export.suppliers_title", "export.suppliers_body")
        self.invoices_card = self._card("file-text", "export.invoices_title", "export.invoices_body")
        self.export_btn = QPushButton(" " + tr("export.action"))
        self.export_btn.setProperty("primary", True)
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.setIcon(white_icon("download"))
        self.export_btn.clicked.connect(self.export_requested.emit)
        actions = QHBoxLayout()
        actions.addWidget(self.export_btn, 0, Qt.AlignLeft)
        actions.addStretch(1)

        column = QWidget()
        column.setMinimumWidth(0)
        column.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        column_layout = QVBoxLayout(column)
        column_layout.setContentsMargins(0, 0, 0, 0)
        column_layout.setSpacing(16)
        column_layout.addWidget(self.title)
        column_layout.addWidget(self.subtitle)
        column_layout.addWidget(self.suppliers_card)
        column_layout.addWidget(self.invoices_card)
        column_layout.addLayout(actions)
        column_layout.addStretch(1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 28)
        layout.setAlignment(Qt.AlignTop)
        layout.addWidget(column, 1, Qt.AlignTop)
        self._fit_height()

    def showEvent(self, event):
        super().showEvent(event)
        schedule_fit(self)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        schedule_fit(self)

    def _fit_height(self):
        layout = self.layout()
        if layout is None:
            return
        height = layout.sizeHint().height()
        if height > 0 and self.minimumHeight() != height:
            self.setMinimumHeight(height)

    def _card(self, icon_name, title_key, body_key):
        card = QFrame()
        card.setObjectName("panel")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setMinimumWidth(0)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        icon = QLabel()
        icon.setPixmap(icon_pixmap(icon_name, BLUE, 18))
        icon.setFixedSize(22, 22)
        heading = QLabel(tr(title_key))
        heading.setObjectName("panelTitle")
        heading._key = title_key
        text = QLabel(tr(body_key))
        text.setObjectName("panelHint")
        text.setWordWrap(True)
        text._key = body_key
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(8)
        top.addWidget(icon)
        top.addWidget(heading, 1)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        layout.addLayout(top)
        layout.addWidget(text)
        card._heading = heading
        card._text = text
        return card

    def retranslate(self):
        self.title.setText(tr("export.title"))
        self.subtitle.setText(tr("export.subtitle"))
        self.export_btn.setText(" " + tr("export.action"))
        for card in (self.suppliers_card, self.invoices_card):
            card._heading.setText(tr(card._heading._key))
            card._text.setText(tr(card._text._key))

    def set_busy(self, busy):
        self.export_btn.setEnabled(not busy)
        self.export_btn.setText((" " + tr("export.working")) if busy else (" " + tr("export.action")))
