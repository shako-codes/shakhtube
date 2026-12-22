import re
import webbrowser
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QLineEdit,
    QProgressBar,
    QFileDialog,
    QMessageBox,
    QStackedWidget,
    QListWidget,
    QApplication,
    QCheckBox,
    QSystemTrayIcon,
    QMenu,
    QSizePolicy
)

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QAction, QIcon

from src.settings import AppSettings
from src.styles import APP_STYLESHEET
from src.downloader import DownloadWorker

from src.services.sound_manager import SoundManager
from src.services.runtime_paths import get_icon_path

from src.ui.format_selector import FormatSelector
from src.ui.quality_selector import QualitySelector
from src.ui.onboarding import OnboardingDialog
from src.ui.about import AboutDialog
from src.ui.settings_page import SettingsPage
from src.ui.branding import set_application_logo


APP_NAME = "ShakhTube"
APP_VERSION = "2.0.0"


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.settings = AppSettings()
        self.sound_manager = SoundManager(self.settings, self)

        self.worker = None
        self.history = []
        self.last_clipboard_text = ""
        self._centered_on_show = False

        self.setWindowTitle(
            f"{APP_NAME} {APP_VERSION}"
        )

        self.setMinimumSize(680, 560)
        self.resize(750, 600)

        self.setStyleSheet(APP_STYLESHEET)

        self.load_app_icon()
        self.setup_menu()
        self.setup_ui()
        self.setup_clipboard_monitor()
        self.setup_tray()

        if not self.settings.onboarding_completed:
            self.show_onboarding()

    def load_app_icon(self):

        icon_path = get_icon_path("shakhtube.png")

        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def center_window(self):

        screen = QApplication.primaryScreen()

        if screen is None:
            return

        frame = self.frameGeometry()
        frame.moveCenter(screen.availableGeometry().center())
        self.move(frame.topLeft())

    def showEvent(self, event):

        super().showEvent(event)

        if not self._centered_on_show:
            self._centered_on_show = True
            QTimer.singleShot(0, self.center_window)

    def setup_menu(self):

        menu = self.menuBar()

        app_menu = menu.addMenu("ShakhTube")

        about_action = QAction("About ShakhTube", self)
        about_action.triggered.connect(self.show_about)

        website_action = QAction("Visit Website", self)
        website_action.triggered.connect(self.open_website)

        quit_action = QAction("Quit ShakhTube", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)

        app_menu.addAction(about_action)
        app_menu.addAction(website_action)
        app_menu.addSeparator()
        app_menu.addAction(quit_action)

    def setup_ui(self):

        root = QWidget()
        self.setCentralWidget(root)

        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.create_sidebar(root_layout)

        self.pages = QStackedWidget()

        self.home_page = self.create_home_page()
        self.history_page = self.create_history_page()

        self.settings_page = SettingsPage(
            self.settings
        )

        self.settings_page.settings_changed.connect(
            self.update_clipboard_monitor
        )

        self.pages.addWidget(self.home_page)
        self.pages.addWidget(self.history_page)
        self.pages.addWidget(self.settings_page)

        root_layout.addWidget(self.pages, 1)

        # IMPORTANT: Navigate only after self.pages exists.
        self.navigate("Home")

    def create_sidebar(self, parent_layout):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(160)

        layout = QVBoxLayout(sidebar)

        layout.setContentsMargins(12, 18, 12, 16)
        layout.setSpacing(8)

        logo = QLabel()
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedSize(44, 44)
        set_application_logo(logo, 44)

        name = QLabel("ShakhTube")
        name.setStyleSheet(
            "font-size: 17px; font-weight: bold;"
        )

        version = QLabel("VERSION 2.0.0")
        version.setStyleSheet(
            "font-size: 10px; color: #777777;"
        )

        layout.addWidget(logo)
        layout.addWidget(name)
        layout.addWidget(version)
        layout.addSpacing(20)

        self.navigation_buttons = {}

        for name in ("Home", "History", "Settings"):

            button = QPushButton(name)
            button.setObjectName("navigationButton")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, page=name:
                    self.navigate(page)
            )

            layout.addWidget(button)
            self.navigation_buttons[name] = button

        layout.addStretch()

        parent_layout.addWidget(sidebar)

    def create_home_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(22, 14, 22, 12)
        layout.setSpacing(6)

        header = QWidget()
        header.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed
        )
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(2)

        title = QLabel("Download")
        title.setObjectName("pageTitle")
        title.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed
        )

        subtitle = QLabel(
            "Paste a YouTube link and choose your preferred format."
        )
        subtitle.setObjectName("secondaryText")
        subtitle.setWordWrap(False)
        subtitle.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Fixed
        )

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        self.url_input = QLineEdit()
        self.url_input.setFixedHeight(42)
        self.url_input.setPlaceholderText(
            "Paste YouTube URL here..."
        )

        self.url_input.returnPressed.connect(
            self.start_download
        )

        self.url_input.textChanged.connect(
            self.validate_url_input
        )

        self.format_selector = FormatSelector(
            self.settings.format
        )

        self.format_selector.format_changed.connect(
            self.on_format_changed
        )

        self.quality_selector = QualitySelector(
            self.settings.format,
            self.settings.video_quality,
            self.settings.audio_quality
        )

        self.quality_selector.quality_changed.connect(
            self.on_quality_changed
        )

        folder_row = QHBoxLayout()
        folder_row.setSpacing(10)

        self.folder_label = QLabel(
            f"Save to: {self.settings.download_folder}"
        )

        self.folder_label.setObjectName("secondaryText")
        self.folder_label.setWordWrap(True)

        folder_button = QPushButton("Change Folder")
        folder_button.setMinimumWidth(110)
        folder_button.clicked.connect(self.choose_folder)

        folder_row.addWidget(self.folder_label, 1)
        folder_row.addWidget(folder_button)

        self.download_button = QPushButton("Download")
        self.download_button.setObjectName("primaryButton")
        self.download_button.setFixedHeight(48)
        self.download_button.clicked.connect(
            self.start_download
        )

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("secondaryText")
        self.status_label.setWordWrap(False)

        self.cancel_button = QPushButton("Cancel Download")
        self.cancel_button.setObjectName("cancelButton")
        self.cancel_button.setFixedHeight(48)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setVisible(False)
        self.cancel_button.clicked.connect(
            self.cancel_download
        )

        progress_row = QHBoxLayout()
        progress_row.setSpacing(10)
        self.progress_bar.setMinimumWidth(180)
        self.progress_bar.setFixedHeight(18)
        self.progress_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )
        progress_row.addWidget(self.progress_bar)
        progress_row.addWidget(self.status_label, 1)

        layout.addWidget(header)
        layout.addWidget(self.url_input)
        layout.addWidget(self.format_selector)
        layout.addWidget(self.quality_selector)
        layout.addLayout(folder_row)
        layout.addWidget(self.download_button)
        layout.addWidget(self.cancel_button)
        layout.addLayout(progress_row)

        return page

    def create_history_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        title = QLabel("Download History")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Downloads completed during this session."
        )

        subtitle.setObjectName("secondaryText")

        self.history_list = QListWidget()

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.history_list)

        return page

    def navigate(self, page_name):

        indexes = {
            "Home": 0,
            "History": 1,
            "Settings": 2
        }

        if page_name not in indexes:
            return

        self.pages.setCurrentIndex(indexes[page_name])

        for name, button in self.navigation_buttons.items():
            button.setChecked(name == page_name)

    def on_format_changed(self, format_name):

        self.settings.format = format_name

        self.quality_selector.set_format(format_name)

        self.settings.video_quality = (
            self.quality_selector.video_quality
        )

        self.settings.audio_quality = (
            self.quality_selector.audio_quality
        )

    def on_quality_changed(self, quality):

        if self.format_selector.get_format() == "MP4":
            self.settings.video_quality = quality
        else:
            self.settings.audio_quality = quality

    def choose_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Choose Download Folder",
            self.settings.download_folder
        )

        if folder:

            self.settings.download_folder = folder

            self.folder_label.setText(
                f"Save to: {folder}"
            )

    @staticmethod
    def is_valid_youtube_url(url):

        try:

            parsed = urlparse(url.strip())

            hostname = (parsed.hostname or "").lower()

            allowed_hosts = {
                "youtube.com",
                "www.youtube.com",
                "m.youtube.com",
                "music.youtube.com",
                "youtu.be",
                "www.youtu.be"
            }

            if hostname not in allowed_hosts:
                return False

            if hostname.endswith("youtu.be"):

                video_id = parsed.path.strip("/")

            elif parsed.path == "/watch":

                video_id = parse_qs(
                    parsed.query
                ).get("v", [""])[0]

            elif parsed.path.startswith((
                "/shorts/",
                "/live/",
                "/embed/"
            )):

                video_id = parsed.path.split("/")[2]

            else:
                return False

            return bool(
                re.fullmatch(
                    r"[A-Za-z0-9_-]{11}",
                    video_id
                )
            )

        except Exception:
            return False

    def validate_url_input(self):

        url = self.url_input.text().strip()

        if not url:
            self.url_input.setStyleSheet("")
            return

        if self.is_valid_youtube_url(url):

            self.url_input.setStyleSheet(
                "border: 1px solid #00FF1E;"
            )

        else:

            self.url_input.setStyleSheet(
                "border: 1px solid #AA4444;"
            )

    def start_download(self):

        if self.worker and self.worker.isRunning():
            return

        url = self.url_input.text().strip()

        if not self.is_valid_youtube_url(url):

            QMessageBox.warning(
                self,
                "Invalid URL",
                "Please enter a valid YouTube video URL."
            )

            return

        format_type = self.format_selector.get_format()
        quality = self.quality_selector.get_quality()

        self.worker = DownloadWorker(
            url,
            self.settings.download_folder,
            format_type,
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

        self.worker.cancelled.connect(
            self.download_cancelled
        )

        self.download_button.setEnabled(False)
        self.download_button.setVisible(False)
        self.cancel_button.setEnabled(True)
        self.cancel_button.setVisible(True)

        self.progress_bar.setValue(0)
        self.status_label.setText("Starting download...")

        self.sound_manager.play("download_start")

        self.worker.start()
        self.last_clipboard_text = url
        self.url_input.clear()

    def update_progress(self, data):

        status = data.get("status")

        if status == "downloading":

            percentage = int(
                data.get("percentage", 0)
            )

            self.progress_bar.setValue(percentage)

            speed = data.get("speed", 0)

            speed_text = (
                f"{speed / 1024 / 1024:.2f} MB/s"
                if speed else "Calculating..."
            )

            self.status_label.setText(
                f"Downloading: {percentage}% | {speed_text}"
            )

        elif status == "processing":

            self.progress_bar.setValue(100)

            self.status_label.setText(
                "Processing downloaded file..."
            )

    def download_completed(self, filename):

        self.download_button.setEnabled(True)
        self.download_button.setVisible(True)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setVisible(False)

        self.progress_bar.setValue(100)

        self.status_label.setText(
            "Download completed successfully."
        )

        self.history.append(filename)

        self.history_list.addItem(
            Path(filename).name
        )

        self.sound_manager.play("download_complete")

        self.show_tray_message(
            "Download completed",
            Path(filename).name
        )

        QMessageBox.information(
            self,
            "Download Complete",
            f"Your file was saved here:\n\n{filename}"
        )

        self.worker = None

    def download_failed(self, message):

        self.download_button.setEnabled(True)
        self.download_button.setVisible(True)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setVisible(False)

        self.status_label.setText("Download failed.")

        QMessageBox.critical(
            self,
            "Download Error",
            message
        )

        self.worker = None

    def download_cancelled(self):

        self.download_button.setEnabled(True)
        self.download_button.setVisible(True)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setVisible(False)

        self.status_label.setText(
            "Download cancelled."
        )

        self.worker = None

    def cancel_download(self):

        if self.worker and self.worker.isRunning():

            self.worker.cancel()

            self.cancel_button.setEnabled(False)

            self.status_label.setText(
                "Cancelling download..."
            )

    def setup_clipboard_monitor(self):

        self.clipboard_timer = QTimer(self)

        self.clipboard_timer.timeout.connect(
            self.check_clipboard
        )

        self.clipboard_timer.start(1000)

    def update_clipboard_monitor(self):

        if self.settings.clipboard_enabled:
            self.clipboard_timer.start(1000)
        else:
            self.clipboard_timer.stop()

    def check_clipboard(self):

        if not self.settings.clipboard_enabled:
            return

        clipboard = QApplication.clipboard()

        text = clipboard.text().strip()

        if text == self.last_clipboard_text:
            return

        self.last_clipboard_text = text

        if self.is_valid_youtube_url(text):

            if self.url_input.text().strip() != text:

                self.url_input.setText(text)

                self.sound_manager.play("link_detected")

                self.status_label.setText(
                    "YouTube link detected from clipboard."
                )

    def setup_tray(self):

        self.tray = QSystemTrayIcon(self)

        self.tray.setIcon(self.windowIcon())

        self.tray.setToolTip("ShakhTube")

        menu = QMenu()

        open_action = QAction("Open ShakhTube", self)
        open_action.triggered.connect(self.showNormal)

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.quit)

        menu.addAction(open_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)

    def show_tray_message(self, title, message):

        if QSystemTrayIcon.supportsMessages():
            self.tray.showMessage(
                title,
                message,
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )

    def show_onboarding(self):

        dialog = OnboardingDialog(self)

        dialog.exec()

        self.settings.onboarding_completed = True

    def show_about(self):

        dialog = AboutDialog(
            APP_VERSION,
            self
        )

        dialog.exec()

    def open_website(self):

        webbrowser.open("https://shako.ge")

    def closeEvent(self, event):

        if self.worker and self.worker.isRunning():

            answer = QMessageBox.question(
                self,
                "Download in Progress",
                "A download is running. Quit anyway?"
            )

            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

            self.worker.cancel()
            self.worker.wait(3000)

        event.accept()