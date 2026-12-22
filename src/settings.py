from pathlib import Path
from PySide6.QtCore import QSettings


class AppSettings:

    def __init__(self):
        self.settings = QSettings(
            "ShakhCodes",
            "ShakhTube"
        )

    def get(self, key, default=None, value_type=None):
        if value_type is None:
            return self.settings.value(
                key,
                defaultValue=default
            )

        return self.settings.value(
            key,
            defaultValue=default,
            type=value_type
        )

    def set(self, key, value):
        self.settings.setValue(key, value)
        self.settings.sync()

    @property
    def format(self):
        return self.get("format", "MP4")

    @format.setter
    def format(self, value):
        self.set("format", value)

    @property
    def video_quality(self):
        return self.get("video_quality", "Highest")

    @video_quality.setter
    def video_quality(self, value):
        self.set("video_quality", value)

    @property
    def audio_quality(self):
        return self.get("audio_quality", "320")

    @audio_quality.setter
    def audio_quality(self, value):
        self.set("audio_quality", value)

    @property
    def download_folder(self):
        return self.get(
            "download_folder",
            str(Path.home() / "Downloads")
        )

    @download_folder.setter
    def download_folder(self, value):
        self.set("download_folder", value)

    @property
    def clipboard_enabled(self):
        return self.get("clipboard_enabled", True, bool)

    @clipboard_enabled.setter
    def clipboard_enabled(self, value):
        self.set("clipboard_enabled", value)

    @property
    def sounds_enabled(self):
        return self.get("sounds_enabled", True, bool)

    @sounds_enabled.setter
    def sounds_enabled(self, value):
        self.set("sounds_enabled", value)

    @property
    def onboarding_completed(self):
        return self.get("onboarding_completed", False, bool)

    @onboarding_completed.setter
    def onboarding_completed(self, value):
        self.set("onboarding_completed", value)

    def reset(self):
        self.settings.clear()
        self.settings.sync()