
from pathlib import Path
from PySide6.QtCore import QSettings


class AppSettings:

    def __init__(self):
        self.settings = QSettings(
            "ShakhCodes",
            "ShakhTube"
        )

    
    def get(self, key, default=None, type=None):

        if type is None:
            return self.settings.value(
                key,
                defaultValue=default
            )

        return self.settings.value(
            key,
            defaultValue=default,
            type=type
        )


    def set(self, key, value):
        self.settings.setValue(key, value)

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
        return self.get("clipboard_enabled", True, type=bool)

    @clipboard_enabled.setter
    def clipboard_enabled(self, value):
        self.set("clipboard_enabled", value)

    @property
    def sound_enabled(self):
        return self.get("sound_enabled", True, type=bool)

    @sound_enabled.setter
    def sound_enabled(self, value):
        self.set("sound_enabled", value)
