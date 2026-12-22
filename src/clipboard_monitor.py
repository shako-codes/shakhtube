
import re

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QApplication


class ClipboardMonitor(QObject):

    link_detected = Signal(str)

    YOUTUBE_PATTERN = re.compile(
        r"^(https?://)?"
        r"(www\.)?"
        r"(youtube\.com/watch\?v=|youtu\.be/|"
        r"youtube\.com/shorts/|youtube\.com/live/)"
        r"[A-Za-z0-9_-]{11}"
    )

    def __init__(self, parent=None):
        super().__init__(parent)

        self.clipboard = QApplication.clipboard()
        self.last_link = ""

        self.timer = QTimer(self)
        self.timer.setInterval(700)
        self.timer.timeout.connect(self.check_clipboard)

    def start(self):
        self.timer.start()

    def stop(self):
        self.timer.stop()

    def check_clipboard(self):
        text = self.clipboard.text().strip()

        if not text:
            return

        if len(text) > 2048:
            return

        if text == self.last_link:
            return

        if self.YOUTUBE_PATTERN.match(text):
            self.last_link = text
            self.link_detected.emit(text)
