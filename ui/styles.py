APP_STYLE = """

/* ══════════════════════════════════════════════
   Master Of Folders — design system
   Palette:
     bg          #ffffff
     sidebar-bg  #f7f6f3
     hover       #ebebea
     selected    #e9e9e7
     border      #e9e9e7
     text        #37352f
     muted       #787774
     placeholder #9b9a97
     primary-btn #37352f
     brand       #4B7BEC   ← accent, used sparingly
     success-bg  #f0faf5
     success-fg  #1a7f4e
     danger      #e03e3e
   ══════════════════════════════════════════════ */

* {
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 10pt;
    color: #37352f;
}

QMainWindow, QDialog {
    background: #ffffff;
}

/* ── Sidebar ──────────────────────────────────── */

#sidebar {
    background: #f7f6f3;
    border: none;
}

/* Logo area */
#logoArea {
    background: transparent;
    padding: 18px 14px 10px 14px;
}

#appName {
    color: #37352f;
    font-size: 11pt;
    font-weight: 700;
    letter-spacing: -0.3px;
    background: transparent;
}

#sidebar QListWidget {
    background: transparent;
    border: none;
    outline: none;
    font-size: 9.5pt;
    color: #37352f;
}

#sidebar QListWidget::item {
    padding: 5px 10px;
    border-radius: 4px;
    margin: 1px 6px;
}

#sidebar QListWidget::item:selected {
    background: #e9e9e7;
    color: #37352f;
}

#sidebar QListWidget::item:hover:!selected {
    background: #ebebea;
}

#sidebar QPushButton {
    background: transparent;
    color: #787774;
    border: none;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 9.5pt;
    text-align: left;
}

#sidebar QPushButton:hover {
    background: #ebebea;
    color: #37352f;
}

QPushButton#btnRemove {
    color: #9b9a97;
    font-size: 8.5pt;
    background: transparent;
    border: none;
    padding: 4px 10px;
    text-align: left;
}

QPushButton#btnRemove:hover {
    color: #e03e3e;
    background: #fff2f2;
    border-radius: 4px;
}

/* ── Content area ─────────────────────────────── */

#content {
    background: #ffffff;
}

#welcomeLabel {
    color: #9b9a97;
    font-size: 13pt;
}

/* ── Project header ───────────────────────────── */

#projectTitle {
    font-size: 22pt;
    font-weight: 700;
    color: #37352f;
    letter-spacing: -0.5px;
}

#projectPath {
    font-size: 9pt;
    color: #9b9a97;
}

QPushButton#btnOpenExplorer {
    background: transparent;
    color: #9b9a97;
    border: none;
    font-size: 8.5pt;
    padding: 0;
    text-align: left;
}

QPushButton#btnOpenExplorer:hover {
    color: #37352f;
}

/* ── Action cards ─────────────────────────────── */

QFrame#actionCard {
    background: #f7f6f3;
    border: 1.5px solid #e9e9e7;
    border-radius: 8px;
}

QFrame#actionCard:hover {
    background: #ebebea;
    border-color: #d3d1cb;
}

QFrame#actionCard QLabel#cardTitle {
    font-size: 11pt;
    font-weight: 700;
    color: #37352f;
    letter-spacing: -0.2px;
    background: transparent;
    border: none;
}

QFrame#actionCard QLabel#cardSubtitle {
    font-size: 8.5pt;
    color: #9b9a97;
    background: transparent;
    border: none;
    line-height: 1.4;
}

/* ── Buttons ──────────────────────────────────── */

QPushButton#btnPrimary {
    background: #37352f;
    color: #ffffff;
    border: none;
    border-radius: 5px;
    padding: 8px 18px;
    font-size: 9.5pt;
    font-weight: 600;
    letter-spacing: 0.1px;
}

QPushButton#btnPrimary:hover   { background: #2f2d28; }
QPushButton#btnPrimary:pressed { background: #25231f; }
QPushButton#btnPrimary:disabled {
    background: #e9e9e7;
    color: #9b9a97;
}

QPushButton#btnSecondary {
    background: #ffffff;
    color: #37352f;
    border: 1.5px solid #e9e9e7;
    border-radius: 5px;
    padding: 7px 16px;
    font-size: 9.5pt;
}

QPushButton#btnSecondary:hover {
    background: #f7f6f3;
    border-color: #d3d1cb;
}

QPushButton#btnAddExisting {
    background: transparent;
    color: #787774;
    border: none;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 9.5pt;
    text-align: left;
}

QPushButton#btnAddExisting:hover {
    background: #ebebea;
    color: #37352f;
}

QPushButton#btnDanger {
    background: transparent;
    color: #e03e3e;
    border: 1.5px solid #e9e9e7;
    border-radius: 5px;
    padding: 7px 16px;
    font-size: 9.5pt;
}

QPushButton#btnDanger:hover {
    background: #fff2f2;
    border-color: #e03e3e;
}

/* ── Form controls ────────────────────────────── */

QLineEdit, QComboBox, QSpinBox, QDateEdit {
    background: #ffffff;
    border: 1.5px solid #e9e9e7;
    border-radius: 5px;
    padding: 7px 10px;
    font-size: 9.5pt;
    color: #37352f;
    selection-background-color: #e9e9e7;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
    border-color: #37352f;
}

QLineEdit:read-only {
    background: #f7f6f3;
    color: #787774;
}

QComboBox::drop-down, QDateEdit::drop-down {
    border: none;
    width: 22px;
}

QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1.5px solid #e9e9e7;
    border-radius: 5px;
    selection-background-color: #e9e9e7;
    selection-color: #37352f;
    outline: none;
}

QDateEdit::up-button, QDateEdit::down-button {
    width: 0;
    height: 0;
}

/* ── Checkboxes ───────────────────────────────── */

QCheckBox {
    font-size: 9.5pt;
    color: #37352f;
    spacing: 7px;
}

QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border: 1.5px solid #d3d1cb;
    border-radius: 3px;
    background: #ffffff;
}

QCheckBox::indicator:checked {
    background: #37352f;
    border-color: #37352f;
    image: none;
}

QCheckBox::indicator:checked:after {
    content: "";
}

/* ── Labels ───────────────────────────────────── */

QLabel#formLabel {
    font-size: 8pt;
    color: #787774;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
}

QLabel#stepTitle {
    font-size: 18pt;
    font-weight: 700;
    color: #37352f;
    letter-spacing: -0.4px;
}

QLabel#stepSubtitle {
    font-size: 9.5pt;
    color: #787774;
    line-height: 1.6;
}

/* ── File list (drag-drop) ────────────────────── */

QListWidget#fileList {
    background: #f7f6f3;
    border: 1.5px solid #e9e9e7;
    border-radius: 6px;
    font-size: 9pt;
    color: #37352f;
    outline: none;
}

QListWidget#fileList::item {
    padding: 5px 10px;
    border-radius: 3px;
}

QListWidget#fileList::item:selected {
    background: #e9e9e7;
    color: #37352f;
}

/* ── Tree view ────────────────────────────────── */

QTreeWidget, QTreeView {
    background: #f7f6f3;
    border: 1.5px solid #e9e9e7;
    border-radius: 6px;
    font-size: 9pt;
    color: #37352f;
    outline: none;
}

QTreeWidget::item, QTreeView::item {
    padding: 3px 6px;
    border-radius: 3px;
}

QTreeWidget::item:selected, QTreeView::item:selected {
    background: #e9e9e7;
    color: #37352f;
}

QTreeWidget::item:hover:!selected, QTreeView::item:hover:!selected {
    background: #ebebea;
}

/* ── Tab widget ───────────────────────────────── */

QTabWidget::pane {
    border: 1.5px solid #e9e9e7;
    border-radius: 0 6px 6px 6px;
    background: #ffffff;
    top: -1px;
}

QTabBar {
    background: transparent;
}

QTabBar::tab {
    background: transparent;
    color: #787774;
    padding: 7px 16px;
    border: none;
    font-size: 9.5pt;
    margin-right: 2px;
}

QTabBar::tab:selected {
    color: #37352f;
    font-weight: 600;
    border-bottom: 2px solid #37352f;
    background: transparent;
}

QTabBar::tab:hover:!selected {
    color: #37352f;
    background: #f7f6f3;
    border-radius: 5px 5px 0 0;
}

/* ── Success box ──────────────────────────────── */

#successBox {
    background: #f0faf5;
    border: 1.5px solid #59c194;
    border-radius: 6px;
}

#successLabel {
    color: #1a7f4e;
    font-size: 9.5pt;
}

/* ── Radio button ─────────────────────────────── */

QRadioButton {
    font-size: 9.5pt;
    color: #37352f;
    spacing: 8px;
}

QRadioButton::indicator {
    width: 14px;
    height: 14px;
    border: 1.5px solid #d3d1cb;
    border-radius: 7px;
    background: #ffffff;
}

QRadioButton::indicator:checked {
    border-color: #37352f;
    background: #37352f;
}

/* ── Group box ────────────────────────────────── */

QGroupBox {
    border: 1.5px solid #e9e9e7;
    border-radius: 6px;
    margin-top: 12px;
    padding: 8px;
    font-size: 8.5pt;
    color: #787774;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    background: #ffffff;
}

/* ── Scrollbar ────────────────────────────────── */

QScrollBar:vertical {
    background: transparent;
    width: 7px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #d3d1cb;
    border-radius: 3px;
    min-height: 28px;
}

QScrollBar::handle:vertical:hover { background: #b8b6b1; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

QScrollBar:horizontal {
    background: transparent;
    height: 7px;
}

QScrollBar::handle:horizontal {
    background: #d3d1cb;
    border-radius: 3px;
    min-width: 28px;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

/* ── Divider lines ────────────────────────────── */

QFrame[frameShape="4"] {
    color: #e9e9e7;
    max-height: 1px;
    border: none;
    background: #e9e9e7;
}

/* ── Copyright bar ───────────────────────────── */

#copyrightBar {
    background: #f7f6f3;
    border-top: 1px solid #e9e9e7;
}

QLabel#copyrightLabel {
    font-size: 7.5pt;
    color: #c4c2bd;
    letter-spacing: 0.2px;
    background: transparent;
}

/* ── Input dialog ─────────────────────────────── */
QInputDialog QLineEdit {
    min-width: 280px;
}

/* ── Message box ──────────────────────────────── */
QMessageBox {
    background: #ffffff;
}

QMessageBox QPushButton {
    background: #f7f6f3;
    color: #37352f;
    border: 1.5px solid #e9e9e7;
    border-radius: 5px;
    padding: 6px 16px;
    font-size: 9.5pt;
    min-width: 70px;
}

QMessageBox QPushButton:hover {
    background: #ebebea;
}

QMessageBox QPushButton:default {
    background: #37352f;
    color: #ffffff;
    border-color: #37352f;
}

QMessageBox QPushButton:default:hover {
    background: #2f2d28;
}

"""
