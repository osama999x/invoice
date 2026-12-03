# POLICALÇO brand tokens
BLUE = "#193A9B"
BLUE_HOVER = "#142F7E"
BLUE_SOFT = "#EEF2FF"
RED = "#C51E32"
RED_SOFT = "#FDECEC"
WHITE = "#FFFFFF"
SURFACE = "#F5F6FA"
TEXT = "#202638"
MUTED = "#718096"
GREY_SOFT = "#F3F4F6"
BORDER = "#E4E7F0"
BORDER_STRONG = "#D0D5E4"
SUCCESS = "#15803D"
SUCCESS_SOFT = "#E8F7EF"
WARNING = "#B45309"
WARNING_SOFT = "#FFF7ED"

STYLESHEET = f"""
QMainWindow {{
    background: {SURFACE};
    color: {TEXT};
}}
QWidget#root {{
    background: {SURFACE};
    color: {TEXT};
}}
QWidget#sidebar {{
    background: {WHITE};
    border-right: 1px solid {BORDER};
}}
QLabel#sidebarBrand {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.4px;
}}
QPushButton#navButton {{
    background: transparent;
    border: none;
    border-radius: 10px;
    color: {TEXT};
    text-align: left;
    padding: 10px 12px;
    font-weight: 600;
    font-size: 13px;
}}
QPushButton#navButton:hover {{
    background: {BLUE_SOFT};
    color: {BLUE};
}}
QPushButton#navButton[active="true"] {{
    background: {BLUE_SOFT};
    color: {BLUE};
}}
QPushButton#langButton {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 8px;
    color: {MUTED};
    font-size: 11px;
    font-weight: 700;
    padding: 4px 8px;
    min-height: 18px;
}}
QPushButton#langButton:hover {{
    background: {BLUE_SOFT};
    color: {BLUE};
    border: 1px solid {BORDER};
}}
QPushButton#langButton[active="true"] {{
    background: {BLUE};
    color: {WHITE};
    border: 1px solid {BLUE};
}}
QPushButton#langButton[active="true"]:hover {{
    background: {BLUE_HOVER};
    color: {WHITE};
    border: 1px solid {BLUE_HOVER};
}}
QLabel#pageTitle {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT};
    letter-spacing: -0.3px;
}}
QLabel#pageSubtitle {{
    font-size: 12px;
    color: {MUTED};
}}
QLabel#title {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT};
    letter-spacing: -0.3px;
}}
QLabel#subtitle {{
    font-size: 12px;
    color: {MUTED};
}}
QFrame#statCard {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 14px;
}}
QFrame#statCard:hover {{
    border: 1px solid #C5D0F5;
    background: #FCFCFF;
}}
QLabel#statCaption {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 600;
}}
QLabel#statValue {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT};
    letter-spacing: -0.4px;
}}
QFrame#panel, QFrame#watchPanel, QFrame#dropPanel, QFrame#previewPanel, QFrame#queuePanel {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 16px;
}}
QFrame#watchPanel[live="true"] {{
    border: 1px solid #BBF7D0;
    background: #F8FDF9;
}}
QLabel#previewImage {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QLabel#previewStatus {{
    font-size: 12px;
    font-weight: 600;
    color: {BLUE};
}}
QLabel#previewStatus[idle="true"] {{
    color: {MUTED};
}}
QLabel#previewStatus[done="true"] {{
    color: {SUCCESS};
}}
QLabel#previewFile {{
    font-size: 12px;
    color: {MUTED};
}}
QLabel#panelTitle {{
    color: {TEXT};
    font-size: 16px;
    font-weight: 700;
}}
QLabel#panelHint {{
    color: {MUTED};
    font-size: 12px;
}}
QLabel#dropZone {{
    background: {SURFACE};
    color: {BLUE};
    border: 1.5px dashed {BORDER_STRONG};
    border-radius: 12px;
    font-size: 13px;
    font-weight: 650;
    padding: 14px;
}}
QLabel#dropZone[hot="true"] {{
    background: {BLUE_SOFT};
    color: {BLUE};
    border: 1.5px solid {BLUE};
}}
QFrame#statusLive, QLabel#statusLive {{
    background: {SUCCESS_SOFT};
    color: {SUCCESS};
    border: 1px solid #BBF7D0;
    border-radius: 999px;
    padding: 4px 10px;
    font-weight: 650;
    font-size: 12px;
}}
QFrame#statusIdle, QLabel#statusIdle {{
    background: {SURFACE};
    color: {MUTED};
    border: 1px solid {BORDER};
    border-radius: 999px;
    padding: 4px 10px;
    font-weight: 650;
    font-size: 12px;
}}
QLabel#statusBusy {{
    background: {RED_SOFT};
    color: {RED};
    border: 1px solid #FECACA;
    border-radius: 999px;
    padding: 5px 12px;
    font-weight: 600;
    font-size: 12px;
}}
QLineEdit, QLineEdit#searchBox, QComboBox, QDateTimeEdit {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 8px 12px;
    color: {TEXT};
    selection-background-color: {BLUE_SOFT};
    min-height: 18px;
}}
QLineEdit:focus, QLineEdit#searchBox:focus, QComboBox:focus, QDateTimeEdit:focus {{
    border: 1px solid {BLUE};
    background: {WHITE};
}}
QLineEdit#searchBox {{
    min-height: 22px;
    font-size: 13px;
}}
QComboBox {{
    min-height: 22px;
    font-size: 13px;
    padding: 8px 12px;
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QDateTimeEdit {{
    min-height: 22px;
    font-size: 13px;
    padding: 6px 10px;
}}
QDateTimeEdit::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox QAbstractItemView {{
    background: {WHITE};
    border: 1px solid {BORDER};
    selection-background-color: {BLUE_SOFT};
    selection-color: {TEXT};
    outline: none;
}}
QPushButton {{
    border-radius: 10px;
    padding: 8px 14px;
    font-weight: 600;
    min-height: 20px;
    background: {WHITE};
    color: {TEXT};
    border: 1px solid {BORDER};
}}
QPushButton:hover {{
    background: #F8F9FD;
    border: 1px solid #C5CCE0;
}}
QPushButton:pressed {{
    background: {SURFACE};
}}
QPushButton:disabled {{
    color: {MUTED};
    background: {SURFACE};
    border: 1px solid {BORDER};
}}
QPushButton[primary="true"] {{
    background: {BLUE};
    color: {WHITE};
    border: 1px solid {BLUE};
}}
QPushButton[primary="true"]:hover, QPushButton[primary="true"]:pressed {{
    background: {BLUE_HOVER};
    border: 1px solid {BLUE_HOVER};
}}
QPushButton[danger="true"], QPushButton[watching="true"] {{
    background: {WHITE};
    color: {RED};
    border: 1px solid #FECACA;
}}
QPushButton[danger="true"]:hover, QPushButton[watching="true"]:hover {{
    background: {RED_SOFT};
}}
QPushButton[watching="false"] {{
    background: {BLUE};
    color: {WHITE};
    border: 1px solid {BLUE};
}}
QPushButton[watching="false"]:hover {{
    background: {BLUE_HOVER};
}}
QTableView, QTableWidget {{
    background-color: {WHITE};
    alternate-background-color: #FAFBFE;
    color: {TEXT};
    border: none;
    gridline-color: transparent;
    selection-background-color: {BLUE_SOFT};
    selection-color: {TEXT};
    outline: none;
    font-size: 13px;
}}
QTableView::item, QTableWidget::item {{
    color: {TEXT};
    padding: 8px 12px;
    border-bottom: 1px solid {BORDER};
}}
QTableView::item:hover, QTableWidget::item:hover {{
    background: #F4F7FF;
}}
QTableView::item:selected, QTableWidget::item:selected {{
    background: #E7EDFF;
    color: {TEXT};
}}
QHeaderView::section {{
    background: {WHITE};
    color: {MUTED};
    border: none;
    border-bottom: 1px solid {BORDER};
    padding: 14px 12px;
    font-weight: 700;
    font-size: 12px;
    text-transform: uppercase;
}}
QPlainTextEdit {{
    background: {SURFACE};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 10px;
    font-family: Consolas, "Cascadia Mono", monospace;
    font-size: 12px;
}}
QDialog {{
    background: {SURFACE};
}}
QDialog QLabel {{
    color: {TEXT};
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: #C5CAD8;
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: #9AA3B8;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QFrame#sidebarFooter {{
    background: transparent;
    border-top: 1px solid {BORDER};
}}
QFrame#navMarker {{
    background: {BLUE};
    border: none;
    border-radius: 2px;
}}
QLabel#queueValue {{
    font-size: 18px;
    font-weight: 700;
    color: {TEXT};
    background: transparent;
    border: none;
}}
QLabel#queueValue[idle="true"] {{
    color: {MUTED};
    font-size: 13px;
    font-weight: 650;
}}
QLabel#queueCaption, QLabel#detailCaption {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 650;
    background: transparent;
    border: none;
}}
QLabel#detailValue {{
    color: {TEXT};
    font-size: 13px;
    font-weight: 650;
    background: transparent;
    border: none;
}}
QLabel#fieldError {{
    color: {RED};
    font-size: 12px;
    font-weight: 650;
    background: transparent;
}}
QLineEdit[error="true"] {{
    border: 1px solid {RED};
    background: #FFF8F8;
}}
QLabel#dropTitle {{
    color: {BLUE};
    font-size: 15px;
    font-weight: 700;
    background: transparent;
    border: none;
}}
QLabel#dropHint, QLabel#emptyBody, QLabel#previewFile {{
    color: {MUTED};
    font-size: 12px;
    background: transparent;
    border: none;
}}
QLabel#dropFiles {{
    color: {TEXT};
    font-size: 12px;
    font-weight: 600;
    background: transparent;
    border: none;
}}
QLabel#dropFeedback[level="ok"] {{
    color: {SUCCESS};
    font-size: 12px;
    font-weight: 650;
    background: transparent;
}}
QLabel#dropFeedback[level="error"] {{
    color: {RED};
    font-size: 12px;
    font-weight: 650;
    background: transparent;
}}
QLabel#dropFeedback[level="warning"] {{
    color: {WARNING};
    font-size: 12px;
    font-weight: 650;
    background: transparent;
}}
QLabel#emptyTitle {{
    color: {TEXT};
    font-size: 14px;
    font-weight: 700;
    background: transparent;
    border: none;
}}
QLabel#previewStatus[error="true"] {{
    color: {RED};
}}
QFrame#folderCard, QFrame#exportCard, QFrame#detailPanel {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QLabel#accessOk {{
    background: {SUCCESS_SOFT};
    color: {SUCCESS};
    border-radius: 999px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 700;
}}
QLabel#accessMissing {{
    background: {GREY_SOFT};
    color: {MUTED};
    border-radius: 999px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 700;
}}
QLabel#accessLocked {{
    background: {RED_SOFT};
    color: {RED};
    border-radius: 999px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 700;
}}
QProgressBar#busyBar {{
    border: none;
    background: {BLUE_SOFT};
    border-radius: 2px;
    max-height: 4px;
    min-height: 4px;
}}
QProgressBar#busyBar::chunk {{
    background: {BLUE};
    border-radius: 2px;
}}
QFrame#toast {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#toast[level="success"] {{
    border: 1px solid #BBF7D0;
    background: #F6FDF9;
}}
QFrame#toast[level="warning"] {{
    border: 1px solid #FED7AA;
    background: #FFFBF5;
}}
QFrame#toast[level="error"] {{
    border: 1px solid #FECACA;
    background: #FFF8F8;
}}
QFrame#toast[level="info"] {{
    border: 1px solid #C5D0F5;
    background: #F8F9FF;
}}
QLabel#toastText {{
    color: {TEXT};
    font-size: 13px;
    font-weight: 600;
    background: transparent;
    border: none;
}}
QListWidget#activityList {{
    background: transparent;
    border: none;
    outline: none;
}}
QListWidget#activityList::item {{
    background: transparent;
    border: none;
}}
QFrame#logRow {{
    background: transparent;
    border: none;
    border-radius: 8px;
}}
QFrame#logRow[level="success"] {{
    background: #F6FDF9;
}}
QFrame#logRow[level="warning"] {{
    background: #FFFBF5;
}}
QFrame#logRow[level="error"] {{
    background: #FFF8F8;
}}
QLabel#logTime {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 650;
    background: transparent;
    border: none;
}}
QLabel#logText {{
    color: {TEXT};
    font-size: 12px;
    background: transparent;
    border: none;
}}
QWidget#modalDim {{
    background-color: rgba(32, 38, 56, 64);
}}
QScrollArea {{
    background: transparent;
    border: none;
}}
QMessageBox {{
    background: {SURFACE};
}}
QMessageBox QLabel {{
    color: {TEXT};
    font-size: 13px;
}}
QToolTip {{
    background: {TEXT};
    color: {WHITE};
    border: none;
    padding: 6px 8px;
}}
"""

PROCESSED = SUCCESS
DUPLICATES = WARNING
INVOICES = BLUE
TOTAL = RED
UNKNOWN = RED
OTHERS = MUTED
