from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy
)
from PySide6.QtCore import Signal, Qt


class FormatSelector(QWidget):

    format_changed = Signal(str)

    def __init__(self, initial_format="MP4", parent=None):
        super().__init__(parent)

        self.current_format = initial_format

        self.setup_ui()
        self.update_selection()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(8)

        heading_layout = QHBoxLayout()
        heading_layout.setSpacing(8)
        title = QLabel("Download format")
        title.setObjectName("sectionTitle")

        description = QLabel(
            "Choose whether you want video or audio."
        )
        description.setObjectName("secondaryText")
        description.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        heading_layout.addWidget(title)
        heading_layout.addWidget(description, 1)
        main_layout.addLayout(heading_layout)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(10)

        self.mp4_button = self.create_card(
            "MP4",
            "Video with audio",
            "VIDEO"
        )

        self.mp3_button = self.create_card(
            "MP3",
            "Audio only",
            "AUDIO"
        )

        cards_layout.addWidget(self.mp4_button, 1)
        cards_layout.addWidget(self.mp3_button, 1)

        main_layout.addLayout(cards_layout)

    def create_card(self, name, description, icon_text):

        button = QPushButton()
        button.setObjectName("formatCard")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)

        button.setMinimumSize(0, 80)

        button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        layout = QVBoxLayout(button)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        icon = QLabel(icon_text)
        icon.setObjectName("formatIcon")

        label = QLabel(name)
        label.setObjectName("formatName")

        subtitle = QLabel(description)
        subtitle.setObjectName("formatDescription")

        for widget in (icon, label, subtitle):
            widget.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents
            )

        layout.addWidget(icon)
        layout.addWidget(label)
        layout.addWidget(subtitle)

        button.clicked.connect(
            lambda checked=False, value=name:
                self.select_format(value)
        )

        return button

    def select_format(self, value):

        if value not in ("MP4", "MP3"):
            return

        self.current_format = value

        self.update_selection()
        self.format_changed.emit(value)

    def update_selection(self):

        self.mp4_button.setChecked(
            self.current_format == "MP4"
        )

        self.mp3_button.setChecked(
            self.current_format == "MP3"
        )

    def get_format(self):
        return self.current_format