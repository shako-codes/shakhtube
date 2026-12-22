import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from src.main_window import MainWindow


def main():

    QApplication.setAttribute(
        Qt.ApplicationAttribute.AA_DontUseNativeMenuBar,
        False
    )

    app = QApplication(sys.argv)

    app.styleHints().setColorScheme(Qt.ColorScheme.Dark)

    app.setApplicationName("ShakhTube")
    app.setOrganizationName("ShakhCodes")
    app.setApplicationVersion("2.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()