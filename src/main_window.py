
import os

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QFrame,
    QProgressBar, QFileDialog,
    QCheckBox, QListWidget, QMessageBox,
    QStackedWidget, QSystemTrayIcon
)
from PySide6.QtGui import QIcon

from src.downloader import DownloadWorker
from src.clipboard_monitor import ClipboardMonitor
from src.settings import AppSettings


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.settings = AppSettings()
        self.worker = None
        self.history = []

        self.setWindowTitle("ShakhTube")
        self.resize(1000, 680)
        self.setMinimumSize(760, 560)

        self.setup_tray()
        self.setup_interface()
        self.setup_clipboard()

    
    def setup_tray(self):

        self.tray = QSystemTrayIcon(self)

        icon_path = Path(__file__).parent.parent / "assets" / "icon.png"

        if icon_path.exists():
            self.tray.setIcon(QIcon(str(icon_path)))
            self.tray.show()


    def setup_interface(self):

        root = QWidget()
        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 25, 18, 20)

        brand = QLabel("ShakhTube")
        brand.setObjectName("Brand")

        subtitle = QLabel("DOWNLOAD MANAGER")
        subtitle.setObjectName("Subheading")

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(35)

        self.nav_buttons = []

        for name, index in [
            ("⌂   Home", 0),
            ("◷   History", 1),
            ("⚙   Settings", 2)
        ]:

            button = QPushButton(name)
            button.setObjectName("Nav")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self.navigate(i)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

        self.nav_buttons[0].setChecked(True)

        sidebar_layout.addStretch()

        version = QLabel("SHAKHTUBE 1.0.0")
        version.setObjectName("Subheading")

        sidebar_layout.addWidget(version)

        # PAGES

        self.pages = QStackedWidget()

        self.pages.addWidget(self.create_home())
        self.pages.addWidget(self.create_history())
        self.pages.addWidget(self.create_settings())

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages)

        self.setCentralWidget(root)

    def create_home(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(45, 35, 45, 35)
        layout.setSpacing(16)

        heading = QLabel("Download anything.")
        heading.setObjectName("Heading")

        subtitle = QLabel(
            "Your simple YouTube downloader."
        )
        subtitle.setObjectName("Subheading")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        # URL

        url_label = QLabel("YOUTUBE URL")

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText(
            "Paste your YouTube link here..."
        )

        self.url_input.returnPressed.connect(
            self.start_download
        )

        paste_button = QPushButton("Paste")
        paste_button.clicked.connect(
            self.paste_url
        )

        url_row = QHBoxLayout()
        url_row.addWidget(self.url_input)
        url_row.addWidget(paste_button)

        layout.addWidget(url_label)
        layout.addLayout(url_row)

        # DOWNLOAD TYPE

        type_label = QLabel("DOWNLOAD TYPE")

        self.type_selector = QComboBox()
        self.type_selector.addItems([
            "MP4 Video",
            "MP3 Audio"
        ])

        self.type_selector.currentIndexChanged.connect(
            self.update_quality
        )

        layout.addWidget(type_label)
        layout.addWidget(self.type_selector)

        # QUALITY

        quality_label = QLabel("QUALITY")

        self.quality_selector = QComboBox()

        self.quality_selector.addItems([
            "Low",
            "Medium",
            "Highest"
        ])

        layout.addWidget(quality_label)
        layout.addWidget(self.quality_selector)

        # FOLDER

        folder_row = QHBoxLayout()

        self.folder_label = QLabel(
            self.settings.download_folder
        )

        self.folder_label.setWordWrap(True)

        folder_button = QPushButton("Choose folder")

        folder_button.clicked.connect(
            self.choose_folder
        )

        folder_row.addWidget(self.folder_label, 1)
        folder_row.addWidget(folder_button)

        layout.addLayout(folder_row)

        # DOWNLOAD BUTTON

        self.download_button = QPushButton(
            "DOWNLOAD"
        )

        self.download_button.setObjectName("Primary")
        self.download_button.setMinimumHeight(45)

        self.download_button.clicked.connect(
            self.start_download
        )

        layout.addWidget(self.download_button)

        # PROGRESS

        self.progress = QProgressBar()
        self.progress.setValue(0)

        self.progress_text = QLabel(
            "Ready to download."
        )

        self.progress_text.setObjectName("Subheading")

        layout.addWidget(self.progress)
        layout.addWidget(self.progress_text)

        self.cancel_button = QPushButton(
            "Cancel download"
        )

        self.cancel_button.setEnabled(False)

        self.cancel_button.clicked.connect(
            self.cancel_download
        )

        layout.addWidget(self.cancel_button)

        layout.addStretch()

        footer = QLabel(
            "ShakhTube  |  Download. Keep. Enjoy."
        )

        footer.setObjectName("Subheading")

        layout.addWidget(footer)

        return page

    def create_history(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 35, 40, 35)

        heading = QLabel("Download history")
        heading.setObjectName("Heading")

        self.history_list = QListWidget()

        layout.addWidget(heading)
        layout.addWidget(self.history_list)

        return page

    def create_settings(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)

        heading = QLabel("Settings")
        heading.setObjectName("Heading")

        layout.addWidget(heading)

        self.clipboard_checkbox = QCheckBox(
            "Automatically detect copied YouTube links"
        )

        self.clipboard_checkbox.setChecked(
            self.settings.clipboard_enabled
        )

        self.clipboard_checkbox.toggled.connect(
            self.toggle_clipboard
        )

        self.sound_checkbox = QCheckBox(
            "Play notification sound"
        )

        self.sound_checkbox.setChecked(
            self.settings.sound_enabled
        )

        self.sound_checkbox.toggled.connect(
            self.toggle_sound
        )

        layout.addWidget(self.clipboard_checkbox)
        layout.addWidget(self.sound_checkbox)

        folder_heading = QLabel("Download location")

        layout.addWidget(folder_heading)

        folder_button = QPushButton(
            "Change download folder"
        )

        folder_button.clicked.connect(
            self.choose_folder
        )

        layout.addWidget(folder_button)

        layout.addStretch()

        return page

    def navigate(self, index):

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def update_quality(self):

        is_video = self.type_selector.currentIndex() == 0

        self.quality_selector.clear()

        if is_video:
            self.quality_selector.addItems([
                "Low",
                "Medium",
                "Highest"
            ])
        else:
            self.quality_selector.addItems([
                "128",
                "192",
                "320"
            ])

    def paste_url(self):

        from PySide6.QtWidgets import QApplication

        text = QApplication.clipboard().text().strip()

        self.url_input.setText(text)

    def choose_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Choose download folder",
            self.settings.download_folder
        )

        if folder:
            self.settings.download_folder = folder
            self.folder_label.setText(folder)

    def setup_clipboard(self):

        self.clipboard = ClipboardMonitor(self)

        self.clipboard.link_detected.connect(
            self.on_link_detected
        )

        if self.settings.clipboard_enabled:
            self.clipboard.start()

    def on_link_detected(self, url):

        if self.settings.sound_enabled:
            from PySide6.QtWidgets import QApplication
            QApplication.beep()

        self.url_input.setText(url)

        self.tray.showMessage(
            "ShakhTube",
            "YouTube link detected! Ready to download.",
            QSystemTrayIcon.MessageIcon.Information,
            4000
        )

        self.show()
        self.raise_()
        self.activateWindow()

    def toggle_clipboard(self, enabled):

        self.settings.clipboard_enabled = enabled

        if enabled:
            self.clipboard.start()
        else:
            self.clipboard.stop()

    def toggle_sound(self, enabled):

        self.settings.sound_enabled = enabled

    def start_download(self):

        if self.worker and self.worker.isRunning():
            return

        url = self.url_input.text().strip()

        if not ClipboardMonitor.YOUTUBE_PATTERN.match(url):
            QMessageBox.warning(
                self,
                "Invalid URL",
                "Please enter a valid YouTube video link."
            )
            return

        download_type = (
            "MP4"
            if self.type_selector.currentIndex() == 0
            else "MP3"
        )

        quality = self.quality_selector.currentText()

        self.progress.setValue(0)

        self.progress_text.setText(
            "Preparing download..."
        )

        self.download_button.setEnabled(False)
        self.cancel_button.setEnabled(True)

        self.worker = DownloadWorker(
            url,
            self.settings.download_folder,
            download_type,
            quality,
            self
        )

        self.worker.progress_changed.connect(
            self.update_progress
        )

        self.worker.completed.connect(
            self.download_completed
        )

        self.worker.failed.connect(
            self.download_failed
        )

        self.worker.start()

    def update_progress(self, percentage, speed, eta):

        self.progress.setValue(percentage)

        self.progress_text.setText(
            f"{percentage}%  |  {speed}  |  {eta}"
        )

    def download_completed(self, filename):

        self.progress.setValue(100)

        self.progress_text.setText(
            "Download completed!"
        )

        self.history.append(filename)

        self.history_list.addItem(
            os.path.basename(filename)
        )

        self.download_button.setEnabled(True)
        self.cancel_button.setEnabled(False)

        self.tray.showMessage(
            "ShakhTube",
            "Your download is complete.",
            QSystemTrayIcon.MessageIcon.Information
        )

    def download_failed(self, error):

        self.download_button.setEnabled(True)
        self.cancel_button.setEnabled(False)

        self.progress_text.setText(
            "Download failed or cancelled."
        )

        if "cancelled" not in error.lower():
            QMessageBox.critical(
                self,
                "Download error",
                error
            )

    def cancel_download(self):

        if self.worker and self.worker.isRunning():

            self.worker.cancel()

            self.cancel_button.setEnabled(False)

            self.progress_text.setText(
                "Cancelling download..."
            )

    def closeEvent(self, event):

        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(3000)

        self.clipboard.stop()
        self.tray.hide()

        event.accept()
