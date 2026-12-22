import os
import plistlib
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient
)


ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "dist" / "ShakhTube.app"
DMG_PATH = ROOT / f"ShakhTube-macos-{platform.machine()}.dmg"
ICON_PATH = ROOT / "assets" / "icons" / "shakhtube.png"
BACKGROUND_PATH = ROOT / "assets" / "images" / "dmg-background.png"
VOLUME_NAME = "ShakhTube"
WINDOW_WIDTH = 700
WINDOW_HEIGHT = 500


def create_background():

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    application = QGuiApplication.instance() or QGuiApplication([])

    image = QImage(
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        QImage.Format.Format_ARGB32_Premultiplied
    )

    gradient = QLinearGradient(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    gradient.setColorAt(0, QColor("#151B16"))
    gradient.setColorAt(0.55, QColor("#101411"))
    gradient.setColorAt(1, QColor("#090B09"))
    image.fill(QColor("#101010"))

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.fillRect(image.rect(), gradient)

    glow = QRadialGradient(QPointF(620, 35), 280)
    glow.setColorAt(0, QColor(0, 255, 30, 34))
    glow.setColorAt(1, QColor(0, 255, 30, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(glow)
    painter.drawEllipse(QRectF(360, -245, 520, 520))

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(0, 255, 30, 65), 1))
    painter.drawRoundedRect(
        QRectF(1, 1, WINDOW_WIDTH - 2, WINDOW_HEIGHT - 2),
        18,
        18
    )

    logo = QPixmap(str(ICON_PATH)).scaled(
        56,
        56,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )
    painter.drawPixmap(40, 28, logo)

    title_font = QFont("SF Pro Display", 24, QFont.Weight.Bold)
    painter.setFont(title_font)
    metrics = QFontMetricsF(title_font)
    title_x = 112.0
    title_y = 63.0
    painter.setPen(QColor("#FFFFFF"))
    painter.drawText(QPointF(title_x, title_y), "Shakh")
    title_x += metrics.horizontalAdvance("Shakh")
    painter.setPen(QColor("#00FF1E"))
    painter.drawText(QPointF(title_x, title_y), "Tube")

    painter.setFont(QFont("SF Pro Display", 12))
    painter.setPen(QColor("#A0A8A0"))
    painter.drawText(
        QRectF(112, 70, 350, 24),
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        "YouTube video and audio downloader"
    )

    painter.setFont(QFont("SF Pro Display", 10, QFont.Weight.DemiBold))
    painter.setPen(QColor("#00FF1E"))
    painter.drawText(
        QRectF(470, 39, 190, 25),
        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        "DRAG TO INSTALL"
    )

    painter.setPen(QPen(QColor(255, 255, 255, 24), 1))
    painter.drawLine(40, 112, WINDOW_WIDTH - 40, 112)

    painter.setPen(QPen(QColor("#00FF1E"), 1))
    painter.setBrush(QColor(0, 255, 30, 210))
    painter.drawRoundedRect(QRectF(178, 313, 98, 22), 8, 8)
    painter.drawRoundedRect(QRectF(565, 313, 100, 22), 8, 8)

    arrow = QPainterPath()
    arrow.moveTo(379, 235)
    arrow.lineTo(461, 235)
    arrow.moveTo(445, 219)
    arrow.lineTo(461, 235)
    arrow.lineTo(445, 251)

    glow_pen = QPen(QColor(0, 255, 30, 65), 12)
    glow_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    glow_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(glow_pen)
    painter.drawPath(arrow)

    arrow_pen = QPen(QColor("#00FF1E"), 4)
    arrow_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    arrow_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(arrow_pen)
    painter.drawPath(arrow)

    painter.setFont(QFont("SF Pro Display", 11))
    painter.setPen(QColor("#A0A8A0"))
    painter.drawText(
        QRectF(80, 455, WINDOW_WIDTH - 160, 24),
        Qt.AlignmentFlag.AlignCenter,
        "Drag ShakhTube to Applications to install"
    )

    painter.end()

    if not image.save(str(BACKGROUND_PATH), "PNG"):
        raise OSError(
            f"Unable to create disk image background: {BACKGROUND_PATH}"
        )

    del application


def configure_finder_window(mount_point):

    background = mount_point / ".background" / BACKGROUND_PATH.name
    background_path = str(background).replace("\\", "\\\\").replace('"', '\\"')
    disk_name = mount_point.name.replace("\\", "\\\\").replace('"', '\\"')

    script = f'''
    tell application "Finder"
        tell disk "{disk_name}"
            open
            set current view of container window to icon view
            set toolbar visible of container window to false
            set statusbar visible of container window to false
            set opts to icon view options of container window
            set icon size of opts to 96
            set arrangement of opts to not arranged
            set background picture of opts to (POSIX file "{background_path}")
            set position of item "ShakhTube.app" of container window to {{170, 180}}
            set position of item "Applications" of container window to {{460, 180}}
            set bounds of container window to {{80, 80, 780, 580}}
            update without registering applications
            delay 2
            close
        end tell
    end tell
    '''

    subprocess.run(
        ["osascript", "-e", script],
        check=True
    )


def build_disk_image():

    if not APP_PATH.is_dir():
        raise FileNotFoundError(
            f"Build the application before creating its disk image: {APP_PATH}"
        )

    if not ICON_PATH.is_file():
        raise FileNotFoundError(
            f"Missing application logo: {ICON_PATH}"
        )

    BACKGROUND_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    create_background()

    mounted_path = None
    final_temporary_path = None

    try:
        with tempfile.TemporaryDirectory(
            prefix="shakhtube-dmg-"
        ) as temporary_directory:
            temporary_root = Path(temporary_directory)
            staging = temporary_root / "ShakhTube"
            staging.mkdir()

            shutil.copytree(
                APP_PATH,
                staging / APP_PATH.name,
                symlinks=True
            )
            (staging / "Applications").symlink_to(
                "/Applications",
                target_is_directory=True
            )

            background_directory = staging / ".background"
            background_directory.mkdir()
            shutil.copy2(
                BACKGROUND_PATH,
                background_directory / BACKGROUND_PATH.name
            )

            read_write_image = temporary_root / "ShakhTube-rw.dmg"

            subprocess.run(
                [
                    "hdiutil",
                    "create",
                    "-volname",
                    VOLUME_NAME,
                    "-srcfolder",
                    str(staging),
                    "-format",
                    "UDRW",
                    "-ov",
                    str(read_write_image)
                ],
                check=True
            )

            attachment = subprocess.run(
                [
                    "hdiutil",
                    "attach",
                    "-plist",
                    "-readwrite",
                    "-noverify",
                    "-noautoopen",
                    str(read_write_image)
                ],
                check=True,
                capture_output=True
            )

            disk_info = plistlib.loads(attachment.stdout)
            mounted_path = next(
                Path(entity["mount-point"])
                for entity in disk_info["system-entities"]
                if "mount-point" in entity
            )

            try:
                configure_finder_window(mounted_path)
            finally:
                subprocess.run(
                    ["hdiutil", "detach", str(mounted_path)],
                    check=True
                )
                mounted_path = None

            with tempfile.NamedTemporaryFile(
                prefix=".ShakhTube-",
                suffix=".dmg",
                dir=ROOT,
                delete=False
            ) as output_file:
                final_temporary_path = Path(output_file.name)

            subprocess.run(
                [
                    "hdiutil",
                    "convert",
                    str(read_write_image),
                    "-format",
                    "UDZO",
                    "-imagekey",
                    "zlib-level=9",
                    "-o",
                    str(final_temporary_path),
                    "-ov"
                ],
                check=True
            )

            final_temporary_path.replace(DMG_PATH)
            final_temporary_path = None

    finally:
        if mounted_path is not None:
            subprocess.run(
                ["hdiutil", "detach", str(mounted_path)],
                check=True
            )

        if final_temporary_path is not None:
            final_temporary_path.unlink(missing_ok=True)

    print(f"Created installer disk image: {DMG_PATH}")


def main():

    if sys.platform != "darwin":
        raise RuntimeError(
            "The ShakhTube disk image can only be built on macOS."
        )

    build_disk_image()


if __name__ == "__main__":
    main()
