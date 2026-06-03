import os
from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QPushButton, QButtonGroup, QRadioButton,
    QComboBox, QLineEdit, QFrame, QWidget, QStackedWidget, QMessageBox,
)
from PyQt6.QtCore import Qt

from models.template_model import (
    CONSULTANTS, CONSULTANT_NAMES,
    GARM_AUTHORITIES, GARM_NAMES,
    RECEIVE_CATEGORIES, RECEIVE_NAMES,
)
from core.publisher import (
    receive_consultant_file, receive_garm_file, receive_general_file,
    get_next_consultant_version,
)
from ui.widgets import DragDropFileList

CAT_CONSULTANT = "consultant"
CAT_GARM       = "garm"
CAT_GENERAL    = "general"


def _alpha(project: dict) -> str:
    return project.get("alpha") or project.get("id", "")


class ReceiveDialog(QDialog):
    def __init__(self, project: dict, parent=None):
        super().__init__(parent)
        self.project = project
        self.project_path = Path(project["path"])
        self.alpha_code = _alpha(project)
        self.setWindowTitle("Receive Incoming File")
        self.setMinimumSize(520, 640)
        self.result_path: Path | None = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        title = QLabel("Receive Incoming File")
        title.setObjectName("stepTitle")
        lay.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #dde3f0;")
        lay.addWidget(sep)

        # ── Category ───────────────────────────────────────────
        cat_lbl = QLabel("Source type:")
        cat_lbl.setObjectName("formLabel")
        lay.addWidget(cat_lbl)

        cat_row = QHBoxLayout()
        cat_row.setSpacing(20)
        self.cat_group = QButtonGroup(self)
        self._rb_cons = QRadioButton("  Consultant")
        self._rb_garm = QRadioButton("  Authority / Permit")
        self._rb_gen  = QRadioButton("  General Receive")
        self._rb_cons.setChecked(True)
        for rb in (self._rb_cons, self._rb_garm, self._rb_gen):
            self.cat_group.addButton(rb)
            cat_row.addWidget(rb)
        cat_row.addStretch()
        lay.addLayout(cat_row)

        # ── Detail stack ───────────────────────────────────────
        self.detail_stack = QStackedWidget()
        self.detail_stack.setFixedHeight(110)
        self.detail_stack.addWidget(self._build_consultant_detail())  # 0
        self.detail_stack.addWidget(self._build_garm_detail())        # 1
        self.detail_stack.addWidget(self._build_general_detail())     # 2
        lay.addWidget(self.detail_stack)

        self._rb_cons.toggled.connect(lambda on: on and self._switch(0))
        self._rb_garm.toggled.connect(lambda on: on and self._switch(1))
        self._rb_gen.toggled.connect(lambda on: on and self._switch(2))

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("color: #dde3f0;")
        lay.addWidget(sep2)

        # ── Plans (PDF / DWG / RVT) ────────────────────────────
        plans_hdr = QHBoxLayout()
        plans_lbl = QLabel("Plans  (PDF / DWG / RVT):")
        plans_lbl.setObjectName("formLabel")
        btn_add_plans = QPushButton("+ Add")
        btn_add_plans.setObjectName("btnSecondary")
        btn_add_plans.setFixedWidth(60)
        btn_clr_plans = QPushButton("Clear")
        btn_clr_plans.setObjectName("btnSecondary")
        btn_clr_plans.setFixedWidth(55)
        plans_hdr.addWidget(plans_lbl)
        plans_hdr.addStretch()
        plans_hdr.addWidget(btn_add_plans)
        plans_hdr.addWidget(btn_clr_plans)
        lay.addLayout(plans_hdr)

        self.plans_list = DragDropFileList(
            hint="Drag PDF / DWG / RVT files here",
            file_filter="Plans (*.pdf *.dwg *.rvt);;All files (*)",
        )
        self.plans_list.setMinimumHeight(110)
        self.plans_list.setMaximumHeight(150)
        btn_add_plans.clicked.connect(lambda: self.plans_list.browse_and_add())
        btn_clr_plans.clicked.connect(lambda: self.plans_list.clear_files())
        lay.addWidget(self.plans_list)

        # ── Documents (no versioning) ──────────────────────────
        docs_hdr = QHBoxLayout()
        docs_lbl = QLabel("Documents  (no versioning):")
        docs_lbl.setObjectName("formLabel")
        btn_add_docs = QPushButton("+ Add")
        btn_add_docs.setObjectName("btnSecondary")
        btn_add_docs.setFixedWidth(60)
        btn_clr_docs = QPushButton("Clear")
        btn_clr_docs.setObjectName("btnSecondary")
        btn_clr_docs.setFixedWidth(55)
        docs_hdr.addWidget(docs_lbl)
        docs_hdr.addStretch()
        docs_hdr.addWidget(btn_add_docs)
        docs_hdr.addWidget(btn_clr_docs)
        lay.addLayout(docs_hdr)

        self.docs_list = DragDropFileList(
            hint="Drag documents here — saved without versioning",
        )
        self.docs_list.setMinimumHeight(100)
        self.docs_list.setMaximumHeight(130)
        btn_add_docs.clicked.connect(lambda: self.docs_list.browse_and_add())
        btn_clr_docs.clicked.connect(lambda: self.docs_list.clear_files())
        lay.addWidget(self.docs_list)

        # ── Result ─────────────────────────────────────────────
        self.result_box = QFrame()
        self.result_box.setObjectName("successBox")
        result_inner = QVBoxLayout(self.result_box)
        result_inner.setContentsMargins(10, 8, 10, 8)
        self.result_lbl = QLabel()
        self.result_lbl.setObjectName("successLabel")
        self.result_lbl.setWordWrap(True)
        result_inner.addWidget(self.result_lbl)
        self.result_box.setVisible(False)
        lay.addWidget(self.result_box)

        # ── Buttons ────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_open = QPushButton("Open in Explorer →")
        self.btn_open.setObjectName("btnSecondary")
        self.btn_open.clicked.connect(self._open_result)
        self.btn_open.setVisible(False)
        btn_close = QPushButton("Close")
        btn_close.setObjectName("btnSecondary")
        btn_close.clicked.connect(self.accept)
        self.btn_save = QPushButton("  Save")
        self.btn_save.setObjectName("btnPrimary")
        self.btn_save.clicked.connect(self._execute)
        btn_row.addWidget(self.btn_open)
        btn_row.addWidget(btn_close)
        btn_row.addWidget(self.btn_save)
        lay.addLayout(btn_row)

        self._refresh_version()

    # ── Detail pages ───────────────────────────────────────────
    def _build_consultant_detail(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setContentsMargins(0, 4, 0, 4)
        form.setSpacing(10)

        self.cons_combo = QComboBox()
        for key in CONSULTANTS:
            self.cons_combo.addItem(CONSULTANT_NAMES.get(key, key), key)
        self.cons_combo.currentIndexChanged.connect(self._refresh_version)

        self.ver_edit = QLineEdit()
        self.ver_edit.setFixedWidth(80)
        self.ver_edit.setPlaceholderText("v01")

        def lbl(t):
            l = QLabel(t)
            l.setObjectName("formLabel")
            return l

        form.addRow(lbl("Consultant:"), self.cons_combo)
        form.addRow(lbl("Version:"),    self.ver_edit)
        return w

    def _build_garm_detail(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setContentsMargins(0, 4, 0, 4)
        form.setSpacing(10)

        self.garm_combo = QComboBox()
        for key in GARM_AUTHORITIES:
            self.garm_combo.addItem(GARM_NAMES.get(key, key), key)

        dir_row = QWidget()
        dir_lay = QHBoxLayout(dir_row)
        dir_lay.setContentsMargins(0, 0, 0, 0)
        dir_lay.setSpacing(16)
        self.garm_dir_group = QButtonGroup(self)
        self._rb_recv      = QRadioButton("Incoming (Receive)")
        self._rb_sent_garm = QRadioButton("Outgoing (Sent)")
        self._rb_recv.setChecked(True)
        self.garm_dir_group.addButton(self._rb_recv)
        self.garm_dir_group.addButton(self._rb_sent_garm)
        dir_lay.addWidget(self._rb_recv)
        dir_lay.addWidget(self._rb_sent_garm)
        dir_lay.addStretch()

        def lbl(t):
            l = QLabel(t)
            l.setObjectName("formLabel")
            return l

        form.addRow(lbl("Authority:"), self.garm_combo)
        form.addRow(lbl("Direction:"), dir_row)
        return w

    def _build_general_detail(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setContentsMargins(0, 4, 0, 4)

        self.gen_combo = QComboBox()
        for key in RECEIVE_CATEGORIES:
            self.gen_combo.addItem(RECEIVE_NAMES.get(key, key), key)

        cat_lbl = QLabel("Category:")
        cat_lbl.setObjectName("formLabel")
        form.addRow(cat_lbl, self.gen_combo)
        return w

    # ── Logic ──────────────────────────────────────────────────
    def _switch(self, idx: int):
        self.detail_stack.setCurrentIndex(idx)
        if idx == 0:
            self._refresh_version()

    def _refresh_version(self):
        if not self.alpha_code:
            return
        consultant = self.cons_combo.currentData()
        ver = get_next_consultant_version(self.project, consultant)
        self.ver_edit.setText(ver)

    def _category(self) -> str:
        if self._rb_cons.isChecked():
            return CAT_CONSULTANT
        if self._rb_garm.isChecked():
            return CAT_GARM
        return CAT_GENERAL

    def _execute(self):
        plan_files = self.plans_list.files
        doc_files  = self.docs_list.files

        if not plan_files and not doc_files:
            QMessageBox.warning(self, "No Files", "Please select at least one file.")
            return
        if not self.alpha_code:
            QMessageBox.warning(
                self, "Missing Code",
                "This project has no letter code (XXXX).\n"
                "Remove it from the list and re-add it with both codes."
            )
            return

        cat = self._category()
        try:
            if cat == CAT_CONSULTANT:
                consultant = self.cons_combo.currentData()
                ver = self.ver_edit.text().strip() or "v01"
                dest = receive_consultant_file(
                    self.project, consultant, ver, plan_files, doc_files,
                )
            elif cat == CAT_GARM:
                auth      = self.garm_combo.currentData()
                direction = "Recieve" if self._rb_recv.isChecked() else "Sent"
                dest = receive_garm_file(
                    self.project, auth, direction, plan_files, doc_files,
                )
            else:
                cat_key = self.gen_combo.currentData()
                dest = receive_general_file(
                    self.project, cat_key, plan_files, doc_files,
                )

            self.result_path = dest
            total = len(plan_files) + len(doc_files)
            self.result_lbl.setText(f"✓  {total} file(s) saved successfully\n\n{dest}")
            self.result_box.setVisible(True)
            self.btn_open.setVisible(True)
            self.btn_save.setEnabled(False)
            self.plans_list.clear_files()
            self.docs_list.clear_files()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _open_result(self):
        if self.result_path and self.result_path.exists():
            os.startfile(str(self.result_path))


ReceiveWizard = ReceiveDialog
