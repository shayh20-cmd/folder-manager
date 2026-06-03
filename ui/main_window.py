import os
from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QListWidget, QListWidgetItem,
    QFrame, QMessageBox, QTreeView,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFileSystemModel, QFont

from models.projects_model import load_projects, remove_project
from ui.new_project_dialog import NewProjectDialog, AddExistingDialog
from ui.receive_wizard import ReceiveDialog
from ui.publish_wizard import PublishDialog
from ui.template_editor import TemplateEditorDialog
from ui.icon import make_logo_pixmap, draw_action_icon, load_logo_sidebar_pixmap
from ui.widgets import ActionCard


def _alpha(project: dict) -> str:
    return project.get("alpha") or project.get("id", "")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_project: dict | None = None
        self._build()

    def _build(self):
        central = QWidget()
        central.setStyleSheet("background: #ffffff;")
        self.setCentralWidget(central)

        outer_lay = QVBoxLayout(central)
        outer_lay.setContentsMargins(0, 0, 0, 0)
        outer_lay.setSpacing(0)

        # ── Main area: sidebar + content ───────────────────────
        main_area = QWidget()
        root_lay = QHBoxLayout(main_area)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        sidebar = self._build_sidebar()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(260)

        self.content = self._build_content()
        self.content.setObjectName("content")

        root_lay.addWidget(sidebar)
        root_lay.addWidget(self.content)
        outer_lay.addWidget(main_area)

        # ── Copyright bar ──────────────────────────────────────
        outer_lay.addWidget(self._build_copyright_bar())

        self._load_projects()

    def _build_copyright_bar(self) -> QWidget:
        from datetime import date
        bar = QWidget()
        bar.setObjectName("copyrightBar")
        bar.setFixedHeight(26)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lbl = QLabel(f"© {date.today().year} Shay Hershkovitz  ·  Master Of Folders")
        lbl.setObjectName("copyrightLabel")
        lay.addWidget(lbl)
        lay.addStretch()
        return bar

    # ── Sidebar ────────────────────────────────────────────────
    def _build_sidebar(self) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: #f7f6f3;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # ── Logo area (full SVG) ────────────────────────────────
        logo_area = QWidget()
        logo_area.setStyleSheet("background: transparent;")
        logo_lay = QHBoxLayout(logo_area)
        logo_lay.setContentsMargins(4, 10, 4, 4)

        logo_lbl = QLabel()
        logo_lbl.setPixmap(load_logo_sidebar_pixmap(126))
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_lbl.setStyleSheet("background: transparent;")
        logo_lay.addStretch()
        logo_lay.addWidget(logo_lbl)
        logo_lay.addStretch()
        lay.addWidget(logo_area)

        lay.addSpacing(24)

        # ── Thin separator ─────────────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #e9e9e7; max-height: 1px; border: none;")
        sep.setFixedHeight(1)
        lay.addWidget(sep)

        # ── Section label ──────────────────────────────────────
        section = QLabel("PROJECTS")
        section.setObjectName("formLabel")
        section.setContentsMargins(14, 10, 0, 4)
        lay.addWidget(section)

        # ── Project list ───────────────────────────────────────
        self.project_list = QListWidget()
        self.project_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.project_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.project_list.currentItemChanged.connect(self._on_project_selected)
        lay.addWidget(self.project_list)

        # ── Bottom buttons ─────────────────────────────────────
        btns = QWidget()
        btns.setStyleSheet("background: #f7f6f3;")
        btns_lay = QVBoxLayout(btns)
        btns_lay.setContentsMargins(6, 6, 6, 12)
        btns_lay.setSpacing(2)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("background: #e9e9e7; max-height: 1px; border: none;")
        sep2.setFixedHeight(1)
        btns_lay.addWidget(sep2)

        btn_new = QPushButton("＋  New Project")
        btn_new.clicked.connect(self._new_project)

        btn_add = QPushButton("↗  Add Existing")
        btn_add.setObjectName("btnAddExisting")
        btn_add.clicked.connect(self._add_existing)

        btn_remove = QPushButton("Remove from list")
        btn_remove.setObjectName("btnRemove")
        btn_remove.clicked.connect(self._remove_project)

        btns_lay.addWidget(btn_new)
        btns_lay.addWidget(btn_add)
        btns_lay.addWidget(btn_remove)
        lay.addWidget(btns)

        return w

    # ── Content ────────────────────────────────────────────────
    def _build_content(self) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: #ffffff;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.welcome_widget = self._build_welcome()
        self.project_panel  = self._build_project_panel()
        self.project_panel.setVisible(False)

        lay.addWidget(self.welcome_widget)
        lay.addWidget(self.project_panel)
        return w

    def _build_welcome(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(0)

        # Hint text
        lbl = QLabel("Select a project  or  create a new one")
        lbl.setObjectName("welcomeLabel")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setWordWrap(True)
        lay.addWidget(lbl)

        return w

    def _build_project_panel(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(48, 40, 48, 32)
        lay.setSpacing(0)

        # ── Title ──────────────────────────────────────────────
        self.lbl_proj_title = QLabel()
        self.lbl_proj_title.setObjectName("projectTitle")
        lay.addWidget(self.lbl_proj_title)
        lay.addSpacing(4)

        path_row = QHBoxLayout()
        path_row.setContentsMargins(0, 0, 0, 0)
        self.lbl_proj_path = QLabel()
        self.lbl_proj_path.setObjectName("projectPath")
        self.btn_open_explorer = QPushButton("Open folder ↗")
        self.btn_open_explorer.setObjectName("btnOpenExplorer")
        self.btn_open_explorer.clicked.connect(self._open_in_explorer)
        path_row.addWidget(self.lbl_proj_path)
        path_row.addStretch()
        path_row.addWidget(self.btn_open_explorer)
        lay.addLayout(path_row)

        lay.addSpacing(28)

        # ── Divider ────────────────────────────────────────────
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet("background: #e9e9e7; max-height: 1px; border: none;")
        div.setFixedHeight(1)
        lay.addWidget(div)

        lay.addSpacing(24)

        # ── Actions ────────────────────────────────────────────
        action_lbl = QLabel("ACTIONS")
        action_lbl.setObjectName("formLabel")
        lay.addWidget(action_lbl)
        lay.addSpacing(10)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(10)

        self.btn_receive = self._action_card(
            "receive", "Receive",
            "Consultant · Authority · Suppliers · PM",
            self._open_receive,
        )
        self.btn_publish = self._action_card(
            "publish", "Publish",
            "PDF / DWG / RVT  →  UPDATED + @sent",
            self._open_publish,
        )
        self.btn_template = self._action_card(
            "template", "Template Editor",
            "Edit default folder structure",
            self._open_template_editor,
        )
        cards_row.addWidget(self.btn_receive)
        cards_row.addWidget(self.btn_publish)
        cards_row.addWidget(self.btn_template)
        lay.addLayout(cards_row)

        lay.addSpacing(28)

        # ── Folder tree ────────────────────────────────────────
        tree_lbl = QLabel("PROJECT FOLDER TREE")
        tree_lbl.setObjectName("formLabel")
        lay.addWidget(tree_lbl)
        lay.addSpacing(8)

        self.fs_model = QFileSystemModel()
        self.fs_model.setRootPath("")

        self.folder_tree = QTreeView()
        self.folder_tree.setModel(self.fs_model)
        for col in range(1, 4):
            self.folder_tree.setColumnHidden(col, True)
        self.folder_tree.setHeaderHidden(True)
        self.folder_tree.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        lay.addWidget(self.folder_tree)

        return w

    def _action_card(self, kind: str, title: str, subtitle: str, handler) -> ActionCard:
        card = ActionCard(draw_action_icon(kind, 22), title, subtitle)
        card.clicked.connect(handler)
        return card

    # ── Project management ─────────────────────────────────────
    def _load_projects(self):
        self.project_list.clear()
        for p in load_projects():
            item = QListWidgetItem(f"  {p['name']}")
            item.setToolTip(f"{p['id']}  {p.get('alpha','')}  —  {p['path']}")
            item.setData(Qt.ItemDataRole.UserRole, p)
            self.project_list.addItem(item)

    def _on_project_selected(self, current, previous):
        if current is None:
            self.current_project = None
            self.welcome_widget.setVisible(True)
            self.project_panel.setVisible(False)
            return

        project = current.data(Qt.ItemDataRole.UserRole)
        self.current_project = project
        self.welcome_widget.setVisible(False)
        self.project_panel.setVisible(True)

        alpha = _alpha(project)
        code_str = f"{project['id']}  ·  {alpha}" if alpha else project["id"]
        self.lbl_proj_title.setText(project["name"])
        self.lbl_proj_path.setText(f"{code_str}   ·   {project['path']}")

        path = project["path"]
        if Path(path).exists():
            self.folder_tree.setRootIndex(self.fs_model.setRootPath(path))

    def _new_project(self):
        dlg = NewProjectDialog(self)
        if dlg.exec() and dlg.project_data:
            self._load_projects()
            self._select_project(dlg.project_data["id"])

    def _add_existing(self):
        dlg = AddExistingDialog(self)
        if dlg.exec() and dlg.project_data:
            self._load_projects()
            self._select_project(dlg.project_data["id"])

    def _remove_project(self):
        item = self.project_list.currentItem()
        if not item:
            return
        project = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Remove Project",
            f"Remove '{project['name']}' from the list?\n(Folders will NOT be deleted)",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            remove_project(project["id"])
            self._load_projects()

    def _select_project(self, numeric_id: str):
        for i in range(self.project_list.count()):
            item = self.project_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole).get("id") == numeric_id:
                self.project_list.setCurrentItem(item)
                break

    def _open_in_explorer(self):
        if self.current_project:
            path = self.current_project["path"]
            if Path(path).exists():
                os.startfile(path)
            else:
                QMessageBox.warning(self, "Not Found", "Project folder does not exist.")

    # ── Actions ────────────────────────────────────────────────
    def _open_receive(self):
        if self._ensure_project():
            ReceiveDialog(self.current_project, self).exec()

    def _open_publish(self):
        if self._ensure_project():
            PublishDialog(self.current_project, self).exec()

    def _open_template_editor(self):
        TemplateEditorDialog(self).exec()

    def _ensure_project(self) -> bool:
        if not self.current_project:
            QMessageBox.information(self, "No Project Selected", "Please select a project first.")
            return False
        if not Path(self.current_project["path"]).exists():
            QMessageBox.warning(self, "Folder Not Found", "The project folder is not accessible.")
            return False
        return True
