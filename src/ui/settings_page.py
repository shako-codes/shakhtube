from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QCheckBox,
    QPushButton,
    QHBoxLayout
)
from PySide6.QtCore import Signal


class SettingsPage(QWidget):

    settings_changed = Signal()

    def __init__(self, settings, parent=None):
        super().__init__(parent)

        self.settings = settings

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Manage your ShakhTube preferences."
        )

        subtitle.setObjectName("secondaryText")

        self.clipboard_checkbox = QCheckBox(
            "Automatically detect copied YouTube links"
        )

        self.clipboard_checkbox.setChecked(
            self.settings.clipboard_enabled
        )

        self.sounds_checkbox = QCheckBox(
            "Enable application sounds"
        )

        self.sounds_checkbox.setChecked(
            self.settings.sounds_enabled
        )

        self.clipboard_checkbox.stateChanged.connect(
            self.save_settings
        )

        self.sounds_checkbox.stateChanged.connect(
            self.save_settings
        )

        reset_button = QPushButton("Reset preferences")
        reset_button.clicked.connect(self.reset_settings)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(20)
        layout.addWidget(self.clipboard_checkbox)
        layout.addWidget(self.sounds_checkbox)
        layout.addWidget(reset_button)
        layout.addStretch()

    def save_settings(self):

        self.settings.clipboard_enabled = (
            self.clipboard_checkbox.isChecked()
        )

        self.settings.sounds_enabled = (
            self.sounds_checkbox.isChecked()
        )

        self.settings_changed.emit()

    def reset_settings(self):

        self.clipboard_checkbox.setChecked(True)
        self.sounds_checkbox.setChecked(True)

        self.save_settings()