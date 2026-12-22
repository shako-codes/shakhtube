import platform
import sys
from pathlib import Path


def get_binary_directory():
    return f"macos-{platform.machine()}"


def resource_path(*parts):
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parents[2]

    return base.joinpath(*parts)


def get_binary_path(filename):
    binary_directory = get_binary_directory()
    candidates = [
        resource_path("binaries", binary_directory, filename),
        resource_path("binaries", filename),
    ]

    if getattr(sys, "frozen", False) and sys.platform == "darwin":
        app_resources = (
            Path(sys.executable).resolve().parent.parent /
            "Resources"
        )
        candidates.insert(
            0,
            app_resources / "binaries" / binary_directory / filename
        )

    for path in candidates:
        if path.is_file():
            return path

    raise FileNotFoundError(
        f"ShakhTube could not find {filename}."
    )


def get_ffmpeg_path():
    return get_binary_path("ffmpeg")


def get_ffprobe_path():
    return get_binary_path("ffprobe")


def get_sound_path(filename):
    return resource_path("assets", "sounds", filename)


def get_icon_path(filename):
    return resource_path("assets", "icons", filename)