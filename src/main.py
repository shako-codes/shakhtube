
import sys

from pathlib import Path

from PySide6.QtWidgets import QApplication

from src.main_window import MainWindow
from src.styles import APP_STYLE


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("ShakhTube")
    app.setOrganizationName("ShakhCodes")
    app.setApplicationVersion("1.0.0")

    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
