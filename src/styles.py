
APP_STYLESHEET = """
QMainWindow {
    background-color: #101010;
    color: #FFFFFF;
}

QWidget {
    color: #FFFFFF;
    font-family: -apple-system, "SF Pro Display", sans-serif;
    font-size: 13px;
}

QFrame#sidebar {
    background-color: #151515;
    border-right: 1px solid #303030;
}

/* HEADINGS */

QLabel#sectionTitle {
    color: #FFFFFF;
    font-size: 17px;
    font-weight: 700;
}

QLabel#secondaryText {
    color: #888888;
    font-size: 12px;
}

QLabel#pageTitle {
    font-size: 24px;
    font-weight: 750;
}

/* FORMAT AND QUALITY TEXT */

QLabel#formatIcon {
    color: #00FF1E;
    font-size: 11px;
    font-weight: 800;
}

QLabel#formatName,
QLabel#qualityName {
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 700;
}

QLabel#formatDescription,
QLabel#qualityDescription {
    color: #999999;
    font-size: 10px;
}

/* GENERAL BUTTONS */

QPushButton {
    background-color: #1B1B1B;
    border: 1px solid #303030;
    border-radius: 8px;
    padding: 8px 12px;
    color: #FFFFFF;
}

QPushButton:hover {
    background-color: #252525;
    border-color: #555555;
}

QPushButton:checked {
    background-color: #102916;
    border: 2px solid #00FF1E;
    color: #FFFFFF;
}

/* FORMAT CARDS */

QPushButton#formatCard {
    background-color: #1B1B1B;
    border: 1px solid #303030;
    border-radius: 12px;

    min-width: 0;
    min-height: 80px;

    padding: 8px;
    text-align: left;
}

QPushButton#formatCard:hover {
    background-color: #252525;
    border-color: #555555;
}

QPushButton#formatCard:checked {
    background-color: #102916;
    border: 2px solid #00FF1E;
}

/* QUALITY CARDS */

QPushButton#qualityCard {
    background-color: #1B1B1B;
    border: 1px solid #303030;
    border-radius: 12px;

    min-width: 0;
    min-height: 80px;

    padding: 8px;
    text-align: left;
}

QPushButton#qualityCard:hover {
    background-color: #252525;
    border-color: #555555;
}

QPushButton#qualityCard:checked {
    background-color: #102916;
    border: 2px solid #00FF1E;
}

/* DOWNLOAD BUTTON */

QPushButton#primaryButton {
    background-color: #00FF1E;
    color: #000000;
    font-weight: 800;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 16px;
    min-height: 22px;
}

QPushButton#primaryButton:hover {
    background-color: #00D91A;
}

QPushButton#cancelButton {
    background-color: #241818;
    color: #FF8585;
    border: 1px solid #553333;
    border-radius: 10px;
    padding: 9px 16px;
    min-height: 22px;
    font-weight: 700;
}

QPushButton#cancelButton:hover {
    background-color: #321D1D;
    border-color: #844444;
}

/* NAVIGATION */

QPushButton#navigationButton {
    text-align: left;
    padding: 9px 10px;
    background-color: transparent;
    border: none;
    color: #AAAAAA;
    font-size: 12px;
}

QPushButton#navigationButton:checked {
    background-color: #202820;
    color: #00FF1E;
    border-left: 3px solid #00FF1E;
}

/* INPUT */

QLineEdit {
    background-color: #1B1B1B;
    border: 1px solid #303030;
    border-radius: 8px;
    padding: 8px 10px;
    selection-background-color: #00FF1E;
    selection-color: #000000;
}

QLineEdit:focus {
    border: 1px solid #00FF1E;
}

/* PROGRESS */

QProgressBar {
    background-color: #202020;
    border: 1px solid #383838;
    border-radius: 8px;
    height: 16px;
}

QProgressBar::chunk {
    background-color: #00FF1E;
    border-radius: 7px;
    margin: 1px;
}

/* HISTORY */

QListWidget {
    background-color: #151515;
    border: 1px solid #303030;
    border-radius: 10px;
    padding: 5px;
}

QListWidget::item {
    padding: 12px;
    border-bottom: 1px solid #252525;
}

QListWidget::item:selected {
    background-color: #202820;
    color: #00FF1E;
}

/* SETTINGS */

QCheckBox {
    spacing: 10px;
}

QCheckBox::indicator {
    width: 17px;
    height: 17px;
}

/* COMBO BOX */

QComboBox {
    background-color: #1B1B1B;
    border: 1px solid #303030;
    border-radius: 8px;
    padding: 9px;
}

QComboBox QAbstractItemView {
    background-color: #1B1B1B;
    selection-background-color: #00FF1E;
    selection-color: #000000;
}

/* SCROLL AREA */

QScrollArea {
    background-color: #101010;
    border: none;
}

QScrollArea QWidget {
    background-color: transparent;
}

QScrollBar:vertical {
    background: #101010;
    width: 8px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #444444;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #00FF1E;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}
"""
