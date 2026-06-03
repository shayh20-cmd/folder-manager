import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.styles import APP_STYLE
from ui.main_window import MainWindow
from ui.icon import make_app_icon

APP_NAME = "Master Of Folders"


def _excepthook(exc_type, exc_value, exc_tb):
    msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    QMessageBox.critical(None, "Unexpected Error", msg)
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _excepthook


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(APP_STYLE)

    icon = make_app_icon()
    app.setWindowIcon(icon)

    window = MainWindow()
    window.setWindowTitle(APP_NAME)
    window.setWindowIcon(icon)
    window.resize(1100, 720)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
