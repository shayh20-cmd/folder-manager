from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTreeWidget, QTreeWidgetItem, QInputDialog, QMessageBox,
    QTabWidget, QWidget, QListWidget,
)
from PyQt6.QtCore import Qt

from models.template_model import load_template, save_template


class TemplateEditorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Template Editor")
        self.setMinimumSize(640, 560)
        self.template = load_template()
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        title = QLabel("Folder Template Editor")
        title.setObjectName("stepTitle")
        lay.addWidget(title)

        sub = QLabel(
            "Changes apply to new projects only — existing projects are not affected."
        )
        sub.setObjectName("stepSubtitle")
        sub.setWordWrap(True)
        lay.addWidget(sub)

        tabs = QTabWidget()
        tabs.addTab(self._build_structure_tab(), "Folder Structure")
        tabs.addTab(self._build_consultants_tab(), "Consultants")
        tabs.addTab(self._build_garm_tab(), "Authorities")
        lay.addWidget(tabs)

        btns = QHBoxLayout()
        btns.addStretch()
        btn_reset = QPushButton("Reset to Default")
        btn_reset.setObjectName("btnDanger")
        btn_reset.clicked.connect(self._reset)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("btnSecondary")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("  Save Template")
        btn_save.setObjectName("btnPrimary")
        btn_save.clicked.connect(self._save)
        btns.addWidget(btn_reset)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_save)
        lay.addLayout(btns)

    # ── Structure tab ──────────────────────────────────────────
    def _build_structure_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(8)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self._populate_tree()
        lay.addWidget(self.tree)

        actions = QHBoxLayout()
        btn_add = QPushButton("+ Add Folder")
        btn_add.setObjectName("btnSecondary")
        btn_add.clicked.connect(self._add_folder)
        btn_rename = QPushButton("Rename")
        btn_rename.setObjectName("btnSecondary")
        btn_rename.clicked.connect(self._rename_folder)
        btn_del = QPushButton("Delete")
        btn_del.setObjectName("btnDanger")
        btn_del.clicked.connect(self._delete_folder)
        actions.addWidget(btn_add)
        actions.addWidget(btn_rename)
        actions.addWidget(btn_del)
        actions.addStretch()
        lay.addLayout(actions)
        return w

    def _populate_tree(self):
        self.tree.clear()
        for node in self.template.get("structure", []):
            self.tree.addTopLevelItem(self._make_item(node))
        self.tree.expandAll()

    def _make_item(self, node: dict) -> QTreeWidgetItem:
        item = QTreeWidgetItem([node["name"]])
        item.setData(0, Qt.ItemDataRole.UserRole, node)
        for child in node.get("children", []):
            item.addChild(self._make_item(child))
        return item

    def _add_folder(self):
        selected = self.tree.currentItem()
        name, ok = QInputDialog.getText(
            self, "New Folder", "Folder name (use XXXX as the project code placeholder):"
        )
        if not ok or not name.strip():
            return
        new_node = {"name": name.strip()}
        if selected is None:
            self.template["structure"].append(new_node)
        else:
            selected.data(0, Qt.ItemDataRole.UserRole).setdefault("children", []).append(new_node)
        self._populate_tree()

    def _rename_folder(self):
        selected = self.tree.currentItem()
        if not selected:
            QMessageBox.information(self, "Select a folder", "Please select a folder first.")
            return
        new_name, ok = QInputDialog.getText(self, "Rename", "New name:", text=selected.text(0))
        if ok and new_name.strip():
            selected.data(0, Qt.ItemDataRole.UserRole)["name"] = new_name.strip()
            selected.setText(0, new_name.strip())

    def _delete_folder(self):
        selected = self.tree.currentItem()
        if not selected:
            QMessageBox.information(self, "Select a folder", "Please select a folder first.")
            return
        reply = QMessageBox.question(
            self, "Delete",
            f"Delete '{selected.text(0)}' and all its subfolders?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        node = selected.data(0, Qt.ItemDataRole.UserRole)
        parent = selected.parent()
        if parent is None:
            self.template["structure"] = [
                n for n in self.template["structure"] if n is not node
            ]
        else:
            parent_node = parent.data(0, Qt.ItemDataRole.UserRole)
            parent_node["children"] = [
                c for c in parent_node.get("children", []) if c is not node
            ]
        self._populate_tree()

    # ── Consultants tab ────────────────────────────────────────
    def _build_consultants_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(8)

        lay.addWidget(QLabel("Consultants included in the template:"))

        self.cons_list = QListWidget()
        for c in self.template.get("consultants", []):
            self.cons_list.addItem(c)
        lay.addWidget(self.cons_list)

        row = QHBoxLayout()
        btn_add = QPushButton("+ Add")
        btn_add.setObjectName("btnSecondary")
        btn_add.clicked.connect(self._add_consultant)
        btn_del = QPushButton("Remove Selected")
        btn_del.setObjectName("btnDanger")
        btn_del.clicked.connect(self._remove_consultant)
        row.addWidget(btn_add)
        row.addWidget(btn_del)
        row.addStretch()
        lay.addLayout(row)
        return w

    def _add_consultant(self):
        name, ok = QInputDialog.getText(
            self, "New Consultant", "Consultant key (English, no spaces, e.g. acoustics):"
        )
        if ok and name.strip():
            self.template.setdefault("consultants", []).append(name.strip())
            self.cons_list.addItem(name.strip())

    def _remove_consultant(self):
        item = self.cons_list.currentItem()
        if not item:
            return
        key = item.text()
        self.template["consultants"] = [
            c for c in self.template.get("consultants", []) if c != key
        ]
        self.cons_list.takeItem(self.cons_list.row(item))

    # ── Authorities tab ────────────────────────────────────────
    def _build_garm_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(8)

        lay.addWidget(QLabel("Permit / authority entities:"))

        self.garm_list = QListWidget()
        for g in self.template.get("garm_authorities", []):
            self.garm_list.addItem(g)
        lay.addWidget(self.garm_list)

        row = QHBoxLayout()
        btn_add = QPushButton("+ Add")
        btn_add.setObjectName("btnSecondary")
        btn_add.clicked.connect(self._add_garm)
        btn_del = QPushButton("Remove Selected")
        btn_del.setObjectName("btnDanger")
        btn_del.clicked.connect(self._remove_garm)
        row.addWidget(btn_add)
        row.addWidget(btn_del)
        row.addStretch()
        lay.addLayout(row)
        return w

    def _add_garm(self):
        name, ok = QInputDialog.getText(self, "New Authority", "Authority name (English):")
        if ok and name.strip():
            self.template.setdefault("garm_authorities", []).append(name.strip())
            self.garm_list.addItem(name.strip())

    def _remove_garm(self):
        item = self.garm_list.currentItem()
        if not item:
            return
        key = item.text()
        self.template["garm_authorities"] = [
            g for g in self.template.get("garm_authorities", []) if g != key
        ]
        self.garm_list.takeItem(self.garm_list.row(item))

    # ── Save / Reset ───────────────────────────────────────────
    def _save(self):
        try:
            save_template(self.template)
            QMessageBox.information(self, "Saved", "Template saved successfully.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _reset(self):
        from models.template_model import get_default_template
        reply = QMessageBox.question(
            self, "Reset Template",
            "Reset to the original default template?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.template = get_default_template()
            self._populate_tree()
            self.cons_list.clear()
            for c in self.template.get("consultants", []):
                self.cons_list.addItem(c)
            self.garm_list.clear()
            for g in self.template.get("garm_authorities", []):
                self.garm_list.addItem(g)
