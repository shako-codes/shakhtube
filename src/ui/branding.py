from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QLabel

from src.services.runtime_paths import get_icon_path


def set_application_logo(label: QLabel, logical_size: int):

    icon_path = get_icon_path("shakhtube.png")
    icon = QIcon(str(icon_path))

    if icon.isNull():
        raise FileNotFoundError(
            f"Unable to load application logo: {icon_path}"
        )

    screen = QApplication.primaryScreen()
    device_pixel_ratio = (
        screen.devicePixelRatio()
        if screen is not None
        else 1.0
    )

    label.setPixmap(
        icon.pixmap(
            QSize(logical_size, logical_size),
            device_pixel_ratio
        )
    )
