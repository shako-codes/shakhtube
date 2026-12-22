import os
from pathlib import Path

import yt_dlp

from PySide6.QtCore import QThread, Signal

from src.services.runtime_paths import (
    get_ffmpeg_path,
    get_ffprobe_path
)


class DownloadWorker(QThread):

    progress_changed = Signal(dict)
    completed = Signal(str)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(
        self,
        url,
        download_folder,
        format_type="MP4",
        quality="Highest",
        parent=None
    ):

        super().__init__(parent)

        self.url = url
        self.download_folder = Path(download_folder)
        self.format_type = format_type
        self.quality = quality

        self.cancel_requested = False
        self.output_file = None

    def cancel(self):
        self.cancel_requested = True

    def get_ffmpeg_directory(self):

        ffmpeg = get_ffmpeg_path()
        ffprobe = get_ffprobe_path()

        if not os.access(ffmpeg, os.X_OK):
            raise PermissionError(
                "Bundled FFmpeg is not executable."
            )

        if not os.access(ffprobe, os.X_OK):
            raise PermissionError(
                "Bundled FFprobe is not executable."
            )

        return str(ffmpeg.parent)

    def get_format_selector(self):

        if self.quality == "Low":

            return (
                "bestvideo[height<=480]+bestaudio/"
                "best[height<=480]/best"
            )

        if self.quality == "Medium":

            return (
                "bestvideo[height<=720]+bestaudio/"
                "best[height<=720]/best"
            )

        return "bestvideo+bestaudio/best"

    def progress_hook(self, data):

        if self.cancel_requested:
            raise yt_dlp.utils.DownloadError(
                "Download cancelled by user."
            )

        if data.get("status") == "downloading":

            total = (
                data.get("total_bytes")
                or data.get("total_bytes_estimate")
                or 0
            )

            downloaded = data.get("downloaded_bytes", 0)

            percentage = (
                downloaded / total * 100
                if total else 0
            )

            self.progress_changed.emit({
                "status": "downloading",
                "percentage": percentage,
                "speed": data.get("speed") or 0,
                "eta": data.get("eta"),
                "downloaded": downloaded,
                "total": total
            })

        elif data.get("status") == "finished":

            self.progress_changed.emit({
                "status": "processing",
                "percentage": 100,
                "speed": 0,
                "eta": None
            })

    def get_output_template(self):

        self.download_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return str(
            self.download_folder /
            "%(title).180B [%(id)s].%(ext)s"
        )

    def get_options(self):

        options = {
            "outtmpl": self.get_output_template(),
            "ffmpeg_location": self.get_ffmpeg_directory(),
            "noplaylist": True,
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "retries": 3,
            "fragment_retries": 3,
            "continuedl": True,
            "overwrites": False,
            "paths": {
                "home": str(self.download_folder)
            }
        }

        if self.format_type == "MP3":

            options.update({
                "format": "bestaudio/best",

                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": self.quality
                }]
            })

        else:

            options.update({
                "format": self.get_format_selector(),
                "merge_output_format": "mp4"
            })

        return options

    def run(self):

        try:

            if not self.url:
                raise ValueError("Please enter a URL.")

            if self.format_type not in ("MP4", "MP3"):
                raise ValueError("Invalid download format.")

            if self.format_type == "MP4":

                if self.quality not in (
                    "Low", "Medium", "Highest"
                ):
                    raise ValueError("Invalid video quality.")

            else:

                if self.quality not in (
                    "128", "192", "320"
                ):
                    raise ValueError("Invalid audio quality.")

            if self.cancel_requested:
                self.cancelled.emit()
                return

            options = self.get_options()

            with yt_dlp.YoutubeDL(options) as downloader:

                info = downloader.extract_info(
                    self.url,
                    download=True
                )

                if self.cancel_requested:
                    self.cancelled.emit()
                    return

                if not info:
                    raise RuntimeError(
                        "Could not retrieve download information."
                    )

                filename = downloader.prepare_filename(info)

                if self.format_type == "MP3":
                    filename = str(
                        Path(filename).with_suffix(".mp3")
                    )

                filepath = Path(filename)

                if not filepath.exists():

                    candidates = list(
                        self.download_folder.glob(
                            f"*{info.get('id', '')}*"
                        )
                    )

                    candidates = [
                        item for item in candidates
                        if item.is_file()
                    ]

                    if candidates:
                        filepath = candidates[0]

                if not filepath.exists():
                    raise RuntimeError(
                        "Download finished, but the output file "
                        "could not be located."
                    )

                self.output_file = str(filepath)

                self.completed.emit(self.output_file)

        except Exception as error:

            message = str(error)

            if (
                self.cancel_requested
                or "Download cancelled by user" in message
            ):
                self.cancelled.emit()
            else:
                self.failed.emit(message)