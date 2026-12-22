from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QHBoxLayout
)
from PySide6.QtCore import Qt

from src.ui.branding import set_application_logo


class OnboardingDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Welcome to ShakhTube")
        self.setFixedSize(480, 440)

        self.setStyleSheet("""
            QDialog {
                background-color: #101010;
            }

            QLabel {
                color: white;
            }

            QPushButton {
                background-color: #00FF1E;
                color: black;
                border: none;
                border-radius: 9px;
                padding: 13px;
                font-weight: bold;
            }
        """)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 35, 35, 35)
        layout.setSpacing(18)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedSize(104, 104)
        set_application_logo(logo, 104)

        title = QLabel("Welcome to ShakhTube")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
        """)

        subtitle = QLabel(
            "Your simple YouTube downloading experience."
        )

        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #999999;")

        instructions = [
            ("01", "Copy a YouTube video link."),
            ("02", "Choose MP4 video or MP3 audio."),
            ("03", "Select your preferred quality."),
            ("04", "Download and find your file in Downloads.")
        ]

        layout.addWidget(
            logo,
            0,
            Qt.AlignmentFlag.AlignHCenter
        )
        layout.addWidget(title)
        layout.addWidget(subtitle)

        for number, instruction in instructions:

            row = QHBoxLayout()

            number_label = QLabel(number)
            number_label.setStyleSheet("""
                color: #00FF1E;
                font-weight: bold;
                font-size: 15px;
            """)

            text_label = QLabel(instruction)

            row.addWidget(number_label)
            row.addWidget(text_label)

            layout.addLayout(row)

        layout.addStretch()

        start_button = QPushButton("Get Started")
        start_button.clicked.connect(self.accept)

        layout.addWidget(start_button)