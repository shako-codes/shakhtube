from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy
)
from PySide6.QtCore import Signal, Qt


class QualitySelector(QWidget):

    quality_changed = Signal(str)

    VIDEO_OPTIONS = [
        ("Low", "Up to 480p"),
        ("Medium", "Up to 720p"),
        ("Highest", "Best available")
    ]

    AUDIO_OPTIONS = [
        ("128", "Smaller file"),
        ("192", "Balanced quality"),
        ("320", "Highest MP3 quality")
    ]

    def __init__(
        self,
        initial_format="MP4",
        video_quality="Highest",
        audio_quality="320",
        parent=None
    ):

        super().__init__(parent)

        self.current_format = initial_format
        self.video_quality = video_quality
        self.audio_quality = audio_quality

        self.buttons = []

        self.setup_ui()
        self.refresh()

    def setup_ui(self):

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(8)

        heading_layout = QHBoxLayout()
        heading_layout.setSpacing(8)
        self.title = QLabel("Video quality")
        self.title.setObjectName("sectionTitle")

        self.description = QLabel()
        self.description.setObjectName("secondaryText")
        self.description.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.options_layout = QHBoxLayout()
        self.options_layout.setSpacing(8)

        heading_layout.addWidget(self.title)
        heading_layout.addWidget(self.description, 1)
        self.main_layout.addLayout(heading_layout)
        self.main_layout.addLayout(self.options_layout)

    def set_format(self, format_name):

        if format_name not in ("MP4", "MP3"):
            return

        self.current_format = format_name
        self.refresh()

    def refresh(self):

        while self.options_layout.count():

            item = self.options_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

        self.buttons.clear()

        if self.current_format == "MP4":

            self.title.setText("Video quality")

            self.description.setText(
                "Select your preferred video resolution."
            )

            options = self.VIDEO_OPTIONS
            selected = self.video_quality

        else:

            self.title.setText("Audio quality")

            self.description.setText(
                "Select your preferred MP3 bitrate."
            )

            options = self.AUDIO_OPTIONS
            selected = self.audio_quality

        for value, description in options:

            button = self.create_option(
                value,
                description
            )

            self.options_layout.addWidget(button, 1)
            self.buttons.append(button)

        self.select_quality(selected)

    def create_option(self, value, description):

        button = QPushButton()
        button.setObjectName("qualityCard")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)

        button.setMinimumSize(0, 80)

        button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        layout = QVBoxLayout(button)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        name_text = (
            f"{value} kbps"
            if self.current_format == "MP3"
            else value
        )

        name = QLabel(name_text)
        name.setObjectName("qualityName")

        subtitle = QLabel(description)
        subtitle.setObjectName("qualityDescription")
        subtitle.setWordWrap(True)

        for widget in (name, subtitle):
            widget.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents
            )

        layout.addWidget(name)
        layout.addWidget(subtitle)

        button.clicked.connect(
            lambda checked=False, selected=value:
                self.select_quality(selected)
        )

        return button

    def select_quality(self, value):

        options = (
            self.VIDEO_OPTIONS
            if self.current_format == "MP4"
            else self.AUDIO_OPTIONS
        )

        valid_values = [option[0] for option in options]

        if value not in valid_values:
            value = valid_values[-1]

        if self.current_format == "MP4":
            self.video_quality = value
        else:
            self.audio_quality = value

        for button, option in zip(self.buttons, options):
            button.setChecked(option[0] == value)

        self.quality_changed.emit(value)

    def get_quality(self):

        if self.current_format == "MP4":
            return self.video_quality

        return self.audio_quality