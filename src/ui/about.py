from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QPushButton
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl

from src.ui.branding import set_application_logo


class AboutDialog(QDialog):

    def __init__(self, version="2.0.0", parent=None):
        super().__init__(parent)

        self.version = version

        self.setWindowTitle("About ShakhTube")
        self.setFixedSize(380, 340)

        self.setStyleSheet("""
            QDialog {
                background-color: #101010;
            }

            QLabel {
                color: white;
            }

            QPushButton {
                background-color: #1B1B1B;
                border: 1px solid #303030;
                border-radius: 8px;
                padding: 11px;
            }

            QPushButton:hover {
                border-color: #00FF1E;
            }
        """)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(12)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedSize(112, 112)
        set_application_logo(logo, 112)

        title = QLabel("ShakhTube")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
        """)

        version = QLabel(f"Version {self.version}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("color: #888888;")

        description = QLabel(
            "A simple YouTube downloading application."
        )

        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        website = QPushButton("Visit shako.ge")
        website.clicked.connect(self.open_website)

        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)

        layout.addWidget(
            logo,
            0,
            Qt.AlignmentFlag.AlignHCenter
        )
        layout.addWidget(title)
        layout.addWidget(version)
        layout.addWidget(description)
        layout.addStretch()
        layout.addWidget(website)
        layout.addWidget(close_button)

    def open_website(self):

        QDesktopServices.openUrl(
            QUrl("https://shako.ge")
        )