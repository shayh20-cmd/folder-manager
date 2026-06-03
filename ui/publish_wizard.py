import os
from datetime import date
from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QMessageBox,
    QCheckBox, QDateEdit,
)
from PyQt6.QtCore import QDate

from core.publisher import publish_files
from ui.widgets import DragDropFileList


def _alpha(project: dict) -> str:
    return project.get("alpha") or project.get("id", "")


class PublishDialog(QDialog):
    def __init__(self, project: dict, parent=None):
        super().__init__(parent)
        self.project = project
        self.project_path = Path(project["path"])
        self.alpha_code = _alpha(project)
        self.setWindowTitle("Publish Plans")
        self.setMinimumSize(520, 580)
        self.sent_folder: Path | None = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        title = QLabel("Publish Plans")
        title.setObjectName("stepTitle")
        lay.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #dde3f0;")
        lay.addWidget(sep)

        # ── Destination + Date ────────────────────────────────
        opts_row = QHBoxLayout()
        opts_row.setSpacing(10)

        dest_lbl = QLabel("Destination:")
        dest_lbl.setObjectName("formLabel")

        self.chk_updated = QCheckBox("UPDATED")
        self.chk_updated.setChecked(True)
        self.chk_sent = QCheckBox("@sent")
        self.chk_sent.setChecked(True)

        date_lbl = QLabel("Date:")
        date_lbl.setObjectName("formLabel")

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setFixedWidth(120)
        self.date_edit.setDisplayFormat("dd / MM / yyyy")

        opts_row.addWidget(dest_lbl)
        opts_row.addSpacing(4)
        opts_row.addWidget(self.chk_updated)
        opts_row.addWidget(self.chk_sent)
        opts_row.addStretch()
        opts_row.addWidget(date_lbl)
        opts_row.addSpacing(4)
        opts_row.addWidget(self.date_edit)
        lay.addLayout(opts_row)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("color: #dde3f0;")
        lay.addWidget(sep2)

        # ── Plans (PDF / DWG / RVT) ───────────────────────────
        plans_hdr = QHBoxLayout()
        plans_lbl = QLabel("Plans  (PDF / DWG / RVT — sorted automatically):")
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
            hint="Drag PDF / DWG / RVT files here — sorted automatically",
            file_filter="Plans (*.pdf *.dwg *.rvt);;All files (*)",
        )
        self.plans_list.setMinimumHeight(120)
        self.plans_list.setMaximumHeight(160)
        btn_add_plans.clicked.connect(lambda: self.plans_list.browse_and_add())
        btn_clr_plans.clicked.connect(lambda: self.plans_list.clear_files())
        lay.addWidget(self.plans_list)

        # ── Other Documents (→ @sent / DOCS only) ────────────
        docs_hdr = QHBoxLayout()
        docs_lbl = QLabel("Other Documents  (→ @sent / DOCS only):")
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
            hint="Drag documents here — saved to @sent / DOCS (not UPDATED)",
        )
        self.docs_list.setMinimumHeight(100)
        self.docs_list.setMaximumHeight(140)
        btn_add_docs.clicked.connect(lambda: self.docs_list.browse_and_add())
        btn_clr_docs.clicked.connect(lambda: self.docs_list.clear_files())
        lay.addWidget(self.docs_list)

        # ── Result ────────────────────────────────────────────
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

        lay.addStretch()

        # ── Buttons ───────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_open = QPushButton("Open @sent in Explorer →")
        self.btn_open.setObjectName("btnSecondary")
        self.btn_open.clicked.connect(self._open_sent)
        self.btn_open.setVisible(False)
        btn_close = QPushButton("Close")
        btn_close.setObjectName("btnSecondary")
        btn_close.clicked.connect(self.accept)
        self.btn_publish = QPushButton("  Publish")
        self.btn_publish.setObjectName("btnPrimary")
        self.btn_publish.clicked.connect(self._execute)
        btn_row.addWidget(self.btn_open)
        btn_row.addWidget(btn_close)
        btn_row.addWidget(self.btn_publish)
        lay.addLayout(btn_row)

    def _execute(self):
        if not self.alpha_code:
            QMessageBox.warning(
                self, "Missing Code",
                "This project has no letter code (XXXX).\n"
                "Remove it from the list and re-add it with both codes."
            )
            return

        plan_files = self.plans_list.files
        other_files = self.docs_list.files
        if not plan_files and not other_files:
            QMessageBox.warning(self, "No Files", "Please select at least one file to publish.")
            return

        to_updated = self.chk_updated.isChecked()
        to_sent = self.chk_sent.isChecked()
        if not to_updated and not to_sent:
            QMessageBox.warning(
                self, "No Destination",
                "Please check at least one destination (UPDATED or @sent)."
            )
            return

        qd = self.date_edit.date()
        publish_date = date(qd.year(), qd.month(), qd.day())

        try:
            self.sent_folder = publish_files(
                self.project,
                plan_files, other_files,
                to_updated=to_updated,
                to_sent=to_sent,
                publish_date=publish_date,
            )

            total = len(plan_files) + len(other_files)
            destinations = " + ".join(
                (["UPDATED"] if to_updated else []) +
                (["@sent"] if to_sent else [])
            )
            path_line = f"\n{self.sent_folder}" if to_sent else ""
            self.result_lbl.setText(
                f"✓  {total} file(s) published successfully\n"
                f"Destination: {destinations}{path_line}"
            )
            self.result_box.setVisible(True)
            self.btn_open.setVisible(to_sent)
            self.btn_publish.setEnabled(False)
            self.plans_list.clear_files()
            self.docs_list.clear_files()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _open_sent(self):
        if self.sent_folder and self.sent_folder.exists():
            os.startfile(str(self.sent_folder))


PublishWizard = PublishDialog
