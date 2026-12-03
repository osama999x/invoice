"""Full-page storage settings, matching the Settings page layout."""

import os
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from i18n import tr
from ui.icons import muted_icon, white_icon
from ui.motion import schedule_fit
import paths


def _access_state(path):
    try:
        if not path.exists():
            return "missing"
        if os.access(path, os.W_OK):
            return "ok"
        return "locked"
    except OSError:
        return "locked"


class StoragePage(QWidget):
    notice = Signal(str, str)
    save_requested = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("root")
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self._chosen = paths.current_storage_root()
        self._watching = False
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(120)
        self._preview_timer.timeout.connect(self._update_preview)

        self.title = QLabel(tr("dialog.storage.title"))
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.title.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.subtitle = QLabel(tr("dialog.storage.intro"))
        self.subtitle.setObjectName("pageSubtitle")
        self.subtitle.setWordWrap(True)
        self.subtitle.setTextFormat(Qt.RichText)
        self.subtitle.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.subtitle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)

        self.path_edit = QLineEdit(str(self._chosen))
        self.path_edit.setPlaceholderText(r"E:\Invoices")
        self.path_edit.setMinimumWidth(0)
        self.path_edit.textChanged.connect(self._on_path_typed)

        browse = QPushButton(" " + tr("dialog.storage.choose"))
        browse.setProperty("primary", True)
        browse.setCursor(Qt.PointingHandCursor)
        browse.setIcon(white_icon("folder"))
        browse.clicked.connect(self._browse)
        self.browse_btn = browse

        self.open_btn = QPushButton(" " + tr("dialog.storage.open"))
        self.open_btn.setCursor(Qt.PointingHandCursor)
        self.open_btn.setIcon(muted_icon("folder"))
        self.open_btn.clicked.connect(self._open_folder)
        self.reset_btn = QPushButton(tr("dialog.storage.reset"))
        self.reset_btn.setCursor(Qt.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_default)
        self.save_btn = QPushButton(tr("dialog.save"))
        self.save_btn.setProperty("primary", True)
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setIcon(white_icon("check"))
        self.save_btn.clicked.connect(self._save)

        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        path_row.addWidget(self.path_edit, 1)
        path_row.addWidget(browse)
        actions = QHBoxLayout()
        actions.setSpacing(8)
        actions.addWidget(self.open_btn)
        actions.addWidget(self.reset_btn)
        actions.addStretch(1)
        actions.addWidget(self.save_btn)

        self.cards_host = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_host)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(8)

        card = QFrame()
        card.setObjectName("panel")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setMinimumWidth(0)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(12)
        card_layout.addLayout(path_row)
        card_layout.addLayout(actions)
        card_layout.addWidget(self.cards_host)

        column = QWidget()
        column.setMinimumWidth(0)
        column.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        column_layout = QVBoxLayout(column)
        column_layout.setContentsMargins(0, 0, 0, 0)
        column_layout.setSpacing(16)
        column_layout.addWidget(self.title)
        column_layout.addWidget(self.subtitle)
        column_layout.addWidget(card)
        column_layout.addStretch(1)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 28)
        layout.setAlignment(Qt.AlignTop)
        layout.addWidget(column, 1, Qt.AlignTop)
        self.reload(False)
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

    def reload(self, watching=False):
        self._watching = bool(watching)
        self._chosen = paths.current_storage_root()
        self.path_edit.blockSignals(True)
        self.path_edit.setText(str(self._chosen))
        self.path_edit.blockSignals(False)
        self._update_preview()
        self._fit_height()

    def retranslate(self):
        self.title.setText(tr("dialog.storage.title"))
        self.subtitle.setText(tr("dialog.storage.intro"))
        self.browse_btn.setText(" " + tr("dialog.storage.choose"))
        self.open_btn.setText(" " + tr("dialog.storage.open"))
        self.reset_btn.setText(tr("dialog.storage.reset"))
        self.save_btn.setText(tr("dialog.save"))
        self._update_preview()

    def _on_path_typed(self, text):
        text = text.strip().strip('"')
        if not text:
            return
        chosen = Path(text)
        if chosen == self._chosen:
            return
        self._chosen = chosen
        self._preview_timer.start()

    def _clear_cards(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _update_preview(self):
        root = self._chosen
        folders = [
            (tr("dialog.storage.current"), root, None),
            (tr("dialog.storage.input"), root / "input", "input"),
            (tr("dialog.storage.output"), root / "output", "output"),
            (tr("dialog.storage.others"), root / "output" / "Others", None),
            (tr("dialog.storage.database"), root / "invoices.db", None),
        ]
        self._clear_cards()
        for title, path, kind in folders:
            self.cards_layout.addWidget(self._folder_card(title, path, kind))
        schedule_fit(self)

    def _folder_card(self, title, path, kind):
        card = QFrame()
        card.setObjectName("folderCard")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setMinimumWidth(0)
        caption = QLabel(title)
        caption.setObjectName("detailCaption")
        value = QLabel(str(path))
        value.setObjectName("detailValue")
        value.setWordWrap(True)
        value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        state = _access_state(path)
        badge = QLabel(
            tr(
                {
                    "ok": "dialog.storage.access_ok",
                    "missing": "dialog.storage.access_missing",
                    "locked": "dialog.storage.access_locked",
                }[state]
            )
        )
        badge.setObjectName({"ok": "accessOk", "missing": "accessMissing", "locked": "accessLocked"}[state])
        badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.addWidget(caption, 1)
        top.addWidget(badge, 0, Qt.AlignTop)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        layout.addLayout(top)
        layout.addWidget(value)
        if kind == "output":
            note = QLabel(tr("dialog.storage.output_note"))
            note.setObjectName("panelHint")
            layout.addWidget(note)
        if kind == "input":
            note = QLabel()
            note.setObjectName("panelHint")
            note.setWordWrap(True)
            try:
                same = path.resolve() == paths.INPUT_FOLDER.resolve()
            except OSError:
                same = False
            if same and self._watching:
                note.setText(tr("dialog.storage.watching"))
            elif same:
                note.setText(tr("dialog.storage.stopped"))
            else:
                note.setText(tr("dialog.storage.other_folder"))
            layout.addWidget(note)
        return card

    def _browse(self):
        start = str(self._chosen if self._chosen.exists() else paths.APP_ROOT)
        dialog = QFileDialog(self, tr("dialog.storage.choose_title"), start)
        dialog.setFileMode(QFileDialog.Directory)
        dialog.setOption(QFileDialog.ShowDirsOnly, True)
        dialog.setOption(QFileDialog.DontResolveSymlinks, True)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        selected = dialog.selectedFiles()
        if not selected:
            return
        self._chosen = Path(selected[0])
        self.path_edit.blockSignals(True)
        self.path_edit.setText(str(self._chosen))
        self.path_edit.blockSignals(False)
        self._update_preview()

    def _reset_default(self):
        answer = QMessageBox.question(
            self,
            tr("dialog.storage.confirm_reset.title"),
            tr("dialog.storage.confirm_reset.body"),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self._chosen = paths.default_storage_root()
        self.path_edit.blockSignals(True)
        self.path_edit.setText(str(self._chosen))
        self.path_edit.blockSignals(False)
        self._update_preview()

    def _open_folder(self):
        try:
            folder = paths.ensure_writable(self._read_path())
        except OSError as error:
            QMessageBox.warning(self, tr("dialog.storage.cannot_open"), str(error))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def _read_path(self):
        typed = self.path_edit.text().strip().strip('"')
        if not typed:
            raise OSError(tr("dialog.storage.need_path"))
        return Path(typed)

    def _save(self):
        try:
            chosen = paths.normalize_storage_root(self._read_path())
            paths.ensure_writable(chosen)
        except OSError as error:
            QMessageBox.warning(self, tr("dialog.storage.cannot_use"), str(error))
            return
        self._chosen = chosen
        self.save_requested.emit(chosen)
