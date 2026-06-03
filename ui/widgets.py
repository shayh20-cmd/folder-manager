from pathlib import Path

from PyQt6.QtWidgets import (
    QListWidget, QFileDialog, QFrame, QVBoxLayout, QLabel, QSizePolicy,
)
from PyQt6.QtCore import Qt, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPixmap


class DragDropFileList(QListWidget):
    files_changed = pyqtSignal()

    def __init__(self, hint="Drag files here", file_filter="", parent=None):
        super().__init__(parent)
        self._files: list[Path] = []
        self._hint = hint
        self._filter = file_filter
        self.setAcceptDrops(True)
        self.setObjectName("fileList")
        self.setMinimumHeight(90)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.count() == 0:
            p = QPainter(self.viewport())
            p.setPen(QColor("#b8b6b1"))
            p.drawText(
                self.viewport().rect(),
                Qt.AlignmentFlag.AlignCenter,
                self._hint,
            )

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = Path(url.toLocalFile())
                if path.is_file():
                    self._add(path)
            event.acceptProposedAction()
            self.files_changed.emit()
        else:
            super().dropEvent(event)

    def browse_and_add(self):
        chosen, _ = QFileDialog.getOpenFileNames(
            self, "Select Files", "", self._filter or "All Files (*)"
        )
        for f in chosen:
            self._add(Path(f))
        if chosen:
            self.files_changed.emit()

    def clear_files(self):
        self._files.clear()
        self.clear()
        self.files_changed.emit()

    def remove_selected(self):
        for item in reversed(self.selectedItems()):
            row = self.row(item)
            self._files.pop(row)
            self.takeItem(row)
        self.files_changed.emit()

    @property
    def files(self) -> list[Path]:
        return list(self._files)

    def _add(self, path: Path):
        if path not in self._files:
            self._files.append(path)
            self.addItem(path.name)


class ActionCard(QFrame):
    """Clickable card with icon, bold title, and muted subtitle."""

    clicked = pyqtSignal()

    def __init__(self, icon_pix: QPixmap, title: str, subtitle: str, parent=None):
        super().__init__(parent)
        self.setObjectName("actionCard")
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(96)
        self._hovered = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 12)
        lay.setSpacing(4)

        # Icon
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icon_pix)
        icon_lbl.setFixedSize(icon_pix.size())
        icon_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        lay.addWidget(icon_lbl)

        lay.addSpacing(3)

        # Title
        title_lbl = QLabel(title)
        title_lbl.setObjectName("cardTitle")
        title_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        lay.addWidget(title_lbl)

        # Subtitle
        sub_lbl = QLabel(subtitle)
        sub_lbl.setObjectName("cardSubtitle")
        sub_lbl.setWordWrap(True)
        sub_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        lay.addWidget(sub_lbl)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._hovered:
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor('#4B7BEC'))
            margin = 10
            p.drawRoundedRect(
                QRectF(2, margin, 3, self.height() - 2 * margin),
                1.5, 1.5,
            )
            p.end()
