
APP_STYLE = """
QWidget {
    background-color: #101010;
    color: #FFFFFF;
    font-family: "SF Pro Display", "Arial";
    font-size: 13px;
}

QMainWindow {
    background-color: #101010;
}

QFrame#Sidebar {
    background-color: #141414;
    border-right: 1px solid #292929;
}

QFrame#Card {
    background-color: #191919;
    border: 1px solid #303030;
    border-radius: 12px;
}

QLabel#Brand {
    color: #00FF1E;
    font-size: 21px;
    font-weight: bold;
}

QLabel#Heading {
    font-size: 25px;
    font-weight: bold;
    color: #FFFFFF;
}

QLabel#Subheading {
    color: #888888;
    font-size: 12px;
}

QLineEdit {
    background-color: #1B1B1B;
    border: 1px solid #333333;
    border-radius: 8px;
    padding: 12px;
    color: white;
    selection-background-color: #00FF1E;
}

QLineEdit:focus {
    border: 1px solid #00FF1E;
}

QPushButton {
    background-color: #202020;
    border: 1px solid #333333;
    border-radius: 8px;
    padding: 10px 16px;
    color: white;
    font-weight: 600;
}

QPushButton:hover {
    border-color: #00FF1E;
}

QPushButton:pressed {
    background-color: #303030;
}

QPushButton#Primary {
    background-color: #00FF1E;
    color: #000000;
    border: none;
    font-weight: bold;
}

QPushButton#Primary:hover {
    background-color: #00D91A;
}

QPushButton#Primary:disabled {
    background-color: #444444;
    color: #888888;
}

QPushButton#Nav {
    text-align: left;
    background-color: transparent;
    border: none;
    padding: 12px;
    color: #999999;
}

QPushButton#Nav:hover {
    background-color: #222222;
    color: #FFFFFF;
}

QPushButton#Nav:checked {
    background-color: #1D2A1E;
    color: #00FF1E;
}

QComboBox {
    background-color: #1B1B1B;
    border: 1px solid #333333;
    border-radius: 8px;
    padding: 10px;
}

QComboBox QAbstractItemView {
    background-color: #1B1B1B;
    selection-background-color: #263B27;
}

QProgressBar {
    background-color: #303030;
    border: none;
    border-radius: 5px;
    height: 8px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #00FF1E;
    border-radius: 5px;
}

QCheckBox {
    spacing: 10px;
    color: #CCCCCC;
}

QCheckBox::indicator {
    width: 17px;
    height: 17px;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: #101010;
    width: 6px;
}

QScrollBar::handle:vertical {
    background: #444444;
    border-radius: 3px;
}
"""
