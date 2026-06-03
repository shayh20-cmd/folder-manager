import os
import re
from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox,
    QTreeWidget, QTreeWidgetItem, QFrame,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtCore import QRegularExpression

from core.folder_creator import create_project_folders
from models.projects_model import (
    add_project, parse_project_folder,
    detect_alpha_from_folder, scan_folder_map,
)


def _lbl(text: str) -> QLabel:
    l = QLabel(text)
    l.setObjectName("formLabel")
    return l


class NewProjectDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Project")
        self.setMinimumWidth(460)
        self.project_data = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(12)
        lay.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Create New Project")
        title.setObjectName("stepTitle")
        lay.addWidget(title)

        sub = QLabel(
            "Two codes are required:\n"
            "• Numeric code (00-00) — appears in the root project folder name\n"
            "• Letter code (XXXX) — appears in all internal subfolders"
        )
        sub.setObjectName("stepSubtitle")
        sub.setWordWrap(True)
        lay.addWidget(sub)
        lay.addSpacing(4)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setSpacing(10)

        self.numeric_edit = QLineEdit()
        self.numeric_edit.setPlaceholderText("e.g. 24-07")
        self.numeric_edit.setMaxLength(5)
        self.numeric_edit.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"\d{0,2}-?\d{0,2}"))
        )
        self.numeric_edit.textEdited.connect(self._auto_hyphen)

        self.alpha_edit = QLineEdit()
        self.alpha_edit.setPlaceholderText("e.g. ARCH")
        self.alpha_edit.setMaxLength(4)
        self.alpha_edit.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"[A-Za-z]{0,4}"))
        )
        self.alpha_edit.textEdited.connect(lambda t: self.alpha_edit.setText(t.upper()))

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Project name")

        base_row = QHBoxLayout()
        self.base_edit = QLineEdit()
        self.base_edit.setPlaceholderText("Choose folder...")
        self.base_edit.setReadOnly(True)
        btn_browse = QPushButton("Browse...")
        btn_browse.setObjectName("btnSecondary")
        btn_browse.setFixedWidth(80)
        btn_browse.clicked.connect(self._browse_base)
        base_row.addWidget(self.base_edit)
        base_row.addWidget(btn_browse)

        form.addRow(_lbl("Numeric code (00-00):"), self.numeric_edit)
        form.addRow(_lbl("Letter code (XXXX):"),   self.alpha_edit)
        form.addRow(_lbl("Project name:"),          self.name_edit)
        form.addRow(_lbl("Target folder:"),         base_row)
        lay.addLayout(form)

        self.preview_lbl = QLabel()
        self.preview_lbl.setObjectName("stepSubtitle")
        lay.addWidget(self.preview_lbl)

        for w in (self.numeric_edit, self.alpha_edit, self.name_edit):
            w.textChanged.connect(self._update_preview)

        lay.addSpacing(4)
        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("btnSecondary")
        btn_cancel.clicked.connect(self.reject)
        btn_create = QPushButton("  Create Project")
        btn_create.setObjectName("btnPrimary")
        btn_create.clicked.connect(self._create)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_create)
        lay.addLayout(btns)

    def _auto_hyphen(self, text: str):
        digits = text.replace("-", "")
        if len(digits) >= 3:
            formatted = digits[:2] + "-" + digits[2:4]
            self.numeric_edit.blockSignals(True)
            self.numeric_edit.setText(formatted)
            self.numeric_edit.blockSignals(False)

    def _update_preview(self):
        from datetime import date
        today = date.today()
        num   = self.numeric_edit.text().strip()
        alpha = self.alpha_edit.text().strip().upper()
        name  = self.name_edit.text().strip()
        if num and name:
            self.preview_lbl.setText(
                f"Folder:  {today.year}-{today.month:02d}-{num} - {name}/"
                + (f"\n          └── {alpha}-work/" if alpha else "")
            )
        else:
            self.preview_lbl.setText("")

    def _browse_base(self):
        path = QFileDialog.getExistingDirectory(self, "Select target folder")
        if path:
            self.base_edit.setText(path)

    def _create(self):
        numeric = self.numeric_edit.text().strip()
        alpha   = self.alpha_edit.text().strip().upper()
        name    = self.name_edit.text().strip()
        base    = self.base_edit.text().strip()

        if not re.fullmatch(r"\d{2}-\d{2}", numeric):
            QMessageBox.warning(self, "Invalid Input", "Numeric code must be in format 00-00 (e.g. 24-07).")
            return
        if len(alpha) != 4 or not alpha.isalpha():
            QMessageBox.warning(self, "Invalid Input", "Letter code must be exactly 4 letters (e.g. ARCH).")
            return
        if not name:
            QMessageBox.warning(self, "Invalid Input", "Please enter a project name.")
            return
        if not base or not Path(base).exists():
            QMessageBox.warning(self, "Invalid Input", "Please select a valid target folder.")
            return

        try:
            project_root = create_project_folders(base, numeric, alpha, name)
            self.project_data = add_project(numeric, alpha, name, str(project_root))
            reply = QMessageBox.question(
                self, "Project Created",
                f"Project created at:\n{project_root}\n\nOpen in Explorer?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                os.startfile(str(project_root))
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


class AddExistingDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Existing Project")
        self.setMinimumWidth(540)
        self.setMinimumHeight(580)
        self.project_data  = None
        self._project_root = ""
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        lay.setContentsMargins(24, 24, 24, 20)

        title = QLabel("Add Existing Project")
        title.setObjectName("stepTitle")
        lay.addWidget(title)

        sub = QLabel(
            "Select the project root folder.  "
            "Codes and publish folders are auto-detected from the existing structure."
        )
        sub.setObjectName("stepSubtitle")
        sub.setWordWrap(True)
        lay.addWidget(sub)
        lay.addSpacing(6)

        # ── Path ───────────────────────────────────────────────
        path_row = QHBoxLayout()
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Path to project folder...")
        self.path_edit.setReadOnly(True)
        self.path_edit.textChanged.connect(self._scan_folder)
        btn_browse = QPushButton("Browse...")
        btn_browse.setObjectName("btnSecondary")
        btn_browse.setFixedWidth(80)
        btn_browse.clicked.connect(self._browse)
        path_row.addWidget(self.path_edit)
        path_row.addWidget(btn_browse)
        lay.addLayout(path_row)

        # ── Status ─────────────────────────────────────────────
        self.status_lbl = QLabel()
        self.status_lbl.setWordWrap(True)
        self.status_lbl.setObjectName("stepSubtitle")
        self.status_lbl.setVisible(False)
        lay.addWidget(self.status_lbl)

        # ── Project fields ─────────────────────────────────────
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setSpacing(8)

        self.name_edit    = QLineEdit()
        self.name_edit.setPlaceholderText("Project name")
        self.numeric_edit = QLineEdit()
        self.numeric_edit.setMaxLength(5)
        self.numeric_edit.setPlaceholderText("e.g. 24-07")
        self.alpha_edit   = QLineEdit()
        self.alpha_edit.setMaxLength(5)
        self.alpha_edit.setPlaceholderText("auto-detected from subfolders…")
        self.alpha_edit.textEdited.connect(lambda t: self.alpha_edit.setText(t.upper()))

        form.addRow(_lbl("Project name:"),       self.name_edit)
        form.addRow(_lbl("Numeric code:"),        self.numeric_edit)
        form.addRow(_lbl("Letter code (XXXX):"),  self.alpha_edit)
        lay.addLayout(form)

        # ── Divider ────────────────────────────────────────────
        lay.addSpacing(8)
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet("background: #e9e9e7; max-height: 1px; border: none;")
        div.setFixedHeight(1)
        lay.addWidget(div)
        lay.addSpacing(6)

        # ── Publish folders ────────────────────────────────────
        pub_lbl = QLabel("PUBLISH FOLDERS")
        pub_lbl.setObjectName("formLabel")
        lay.addWidget(pub_lbl)

        pub_sub = QLabel(
            "Auto-detected from folder scan.  "
            "Use Browse to override if detection is incorrect."
        )
        pub_sub.setObjectName("stepSubtitle")
        lay.addWidget(pub_sub)
        lay.addSpacing(6)

        pub_form = QFormLayout()
        pub_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        pub_form.setSpacing(8)

        self.sent_edit    = self._path_field(pub_form, "@sent:",        "@sent folder not detected")
        self.upd_pdf_edit = self._path_field(pub_form, "UPDATED PDF:",  "UPDATED-PDF not detected")
        self.upd_dwg_edit = self._path_field(pub_form, "UPDATED DWG:",  "UPDATED-DWG not detected")

        lay.addLayout(pub_form)

        # ── Buttons ────────────────────────────────────────────
        lay.addStretch()
        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("btnSecondary")
        btn_cancel.clicked.connect(self.reject)
        self.btn_add = QPushButton("  Add Project")
        self.btn_add.setObjectName("btnPrimary")
        self.btn_add.clicked.connect(self._add)
        btns.addWidget(btn_cancel)
        btns.addWidget(self.btn_add)
        lay.addLayout(btns)

    def _path_field(self, form: QFormLayout, label: str, placeholder: str) -> QLineEdit:
        """Add a read-only path row with a Browse button to the form."""
        row = QHBoxLayout()
        edit = QLineEdit()
        edit.setReadOnly(True)
        edit.setPlaceholderText(placeholder)
        btn = QPushButton("Browse…")
        btn.setObjectName("btnSecondary")
        btn.setFixedWidth(76)
        btn.clicked.connect(lambda: self._browse_pub_folder(edit))
        row.addWidget(edit)
        row.addWidget(btn)
        form.addRow(_lbl(label), row)
        return edit

    # ── Scanning ───────────────────────────────────────────────
    def _browse(self):
        path = QFileDialog.getExistingDirectory(self, "Select project folder")
        if path:
            self.path_edit.setText(path)

    def _browse_pub_folder(self, edit: QLineEdit):
        start = self._project_root or ""
        path = QFileDialog.getExistingDirectory(self, "Select folder", start)
        if not path:
            return
        if self._project_root:
            try:
                rel = Path(path).relative_to(self._project_root).as_posix()
                edit.setText(rel)
                return
            except ValueError:
                pass
        edit.setText(path)

    def _scan_folder(self, path: str):
        if not path or not Path(path).exists():
            return
        self._project_root = path
        status_lines = []

        # 1. Name + numeric from folder name
        parsed = parse_project_folder(path)
        if parsed:
            numeric_id, name = parsed
            self.numeric_edit.setText(numeric_id)
            self.name_edit.setText(name)
            status_lines.append(f"✓  Numeric code <b>{numeric_id}</b> detected from folder name")
        else:
            self.numeric_edit.clear()
            self.name_edit.setText(Path(path).name)
            status_lines.append("⚠  Numeric code not detected — please enter manually")

        # 2. Alpha from subfolders
        alpha = detect_alpha_from_folder(path)
        if alpha:
            self.alpha_edit.setText(alpha)
            status_lines.append(f"✓  Letter code <b>{alpha}</b> detected from subfolders")
        else:
            self.alpha_edit.clear()
            status_lines.append("⚠  Letter code not detected — please enter manually")

        self.status_lbl.setText("<br>".join(status_lines))
        self.status_lbl.setVisible(True)

        # 3. Publish folder detection
        fm = scan_folder_map(path, alpha or "")
        self.sent_edit.setText(fm.get("sent_dir", ""))
        self.upd_pdf_edit.setText(fm.get("updated_pdf_dir", ""))
        self.upd_dwg_edit.setText(fm.get("updated_dwg_dir", ""))

        pub_found = [k for k in ("sent_dir", "updated_pdf_dir", "updated_dwg_dir") if k in fm]
        if pub_found:
            names = {"sent_dir": "@sent", "updated_pdf_dir": "UPDATED-PDF",
                     "updated_dwg_dir": "UPDATED-DWG"}
            status_lines.append(
                "✓  Publish folders detected: <b>" +
                ", ".join(names[k] for k in pub_found) + "</b>"
            )
        else:
            status_lines.append("⚠  Publish folders not detected — set them manually below")

        self.status_lbl.setText("<br>".join(status_lines))

    # ── Save ───────────────────────────────────────────────────
    def _add(self):
        path    = self.path_edit.text().strip()
        numeric = self.numeric_edit.text().strip()
        alpha   = self.alpha_edit.text().strip().upper()
        name    = self.name_edit.text().strip()

        if not path or not Path(path).exists():
            QMessageBox.warning(self, "Invalid Input", "Please select a valid folder.")
            return
        if not re.fullmatch(r"\d{2}-\d{2}", numeric):
            QMessageBox.warning(self, "Invalid Input",
                "Numeric code must be in format 00-00 (e.g. 24-07).")
            return
        if not alpha or len(alpha) < 3 or not alpha.isalpha():
            QMessageBox.warning(self, "Invalid Input",
                "Letter code must be 3–5 letters (e.g. ARCH).\n"
                "It appears as a prefix in the project subfolders.")
            return
        if not name:
            QMessageBox.warning(self, "Invalid Input", "Please enter a project name.")
            return

        fm: dict = {}
        for key, edit in (
            ("sent_dir",        self.sent_edit),
            ("updated_pdf_dir", self.upd_pdf_edit),
            ("updated_dwg_dir", self.upd_dwg_edit),
        ):
            v = edit.text().strip()
            if v:
                fm[key] = v

        self.project_data = add_project(numeric, alpha, name, path, folder_map=fm or None)
        self.accept()
