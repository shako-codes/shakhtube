
import os
import shutil
from pathlib import Path

import yt_dlp

from PySide6.QtCore import QThread, Signal


class DownloadWorker(QThread):

    progress_changed = Signal(int, str, str)
    completed = Signal(str)
    failed = Signal(str)

    def __init__(
        self,
        url,
        folder,
        download_type,
        quality,
        parent=None
    ):
        super().__init__(parent)

        self.url = url
        self.folder = folder
        self.download_type = download_type
        self.quality = quality
        self.cancelled = False

    def cancel(self):
        self.cancelled = True

    def progress_hook(self, data):

        if self.cancelled:
            raise yt_dlp.utils.DownloadError(
                "Download cancelled."
            )

        if data["status"] == "downloading":

            total = (
                data.get("total_bytes")
                or data.get("total_bytes_estimate")
                or 0
            )

            downloaded = data.get("downloaded_bytes", 0)

            percentage = (
                int(downloaded / total * 100)
                if total else 0
            )

            speed = data.get("speed") or 0
            eta = data.get("eta")

            speed_text = (
                f"{speed / 1024 / 1024:.2f} MB/s"
                if speed else "Calculating..."
            )

            eta_text = (
                f"{eta}s remaining"
                if eta is not None else "Calculating..."
            )

            self.progress_changed.emit(
                percentage,
                speed_text,
                eta_text
            )

        elif data["status"] == "finished":

            self.progress_changed.emit(
                100,
                "Processing...",
                "Almost done"
            )

    def get_options(self):

        options = {
            "outtmpl": os.path.join(
                self.folder,
                "%(title).180B.%(ext)s"
            ),
            "noplaylist": True,
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "continuedl": True,
            "retries": 5,
            "fragment_retries": 5,
            "windowsfilenames": False,
        }

        if self.download_type == "MP3":

            options.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": self.quality,
                }],
            })

        else:

            formats = {
                "Low": (
                    "bestvideo[height<=480]+bestaudio/"
                    "best[height<=480]/best"
                ),
                "Medium": (
                    "bestvideo[height<=720]+bestaudio/"
                    "best[height<=720]/best"
                ),
                "Highest": (
                    "bestvideo+bestaudio/best"
                ),
            }

            options.update({
                "format": formats[self.quality],
                "merge_output_format": "mp4",
            })

        return options

    def run(self):

        try:

            Path(self.folder).mkdir(
                parents=True,
                exist_ok=True
            )

            if shutil.which("ffmpeg") is None:
                raise RuntimeError(
                    "FFmpeg was not found. "
                    "Install it with: brew install ffmpeg"
                )

            options = self.get_options()

            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(
                    self.url,
                    download=True
                )

                if self.cancelled:
                    raise RuntimeError("Download cancelled.")

                filename = ydl.prepare_filename(info)

                if self.download_type == "MP3":
                    filename = os.path.splitext(filename)[0] + ".mp3"

                elif not os.path.exists(filename):
                    filename = os.path.splitext(filename)[0] + ".mp4"

                self.completed.emit(filename)

        except Exception as error:

            self.failed.emit(str(error))
