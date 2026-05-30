"""Stile scuro per la GUI del WiFi Auditor."""

DARK_STYLE = """
QMainWindow {
    background-color: #1e1e1e;
}

QWidget {
    background-color: #1e1e1e;
    color: #d4d4d4;
    font-family: 'Monospace', 'Courier New';
    font-size: 12px;
}

QPushButton {
    background-color: #0d7377;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #149d9e;
}

QPushButton:pressed {
    background-color: #0a5c5f;
}

QPushButton:disabled {
    background-color: #3a3a3a;
    color: #888888;
}

QPushButton#btn_danger {
    background-color: #c0392b;
}

QPushButton#btn_danger:hover {
    background-color: #e74c3c;
}

QPushButton#btn_success {
    background-color: #27ae60;
}

QPushButton#btn_success:hover {
    background-color: #2ecc71;
}

QTableWidget {
    background-color: #252526;
    alternate-background-color: #2d2d2d;
    border: 1px solid #3c3c3c;
    gridline-color: #3c3c3c;
    selection-background-color: #094771;
}

QTableWidget::item {
    padding: 6px;
}

QHeaderView::section {
    background-color: #333333;
    padding: 8px;
    border: 1px solid #3c3c3c;
    font-weight: bold;
    color: #0d7377;
}

QTabWidget::pane {
    border: 1px solid #3c3c3c;
    background-color: #1e1e1e;
}

QTabBar::tab {
    background-color: #2d2d2d;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: #0d7377;
    color: white;
}

QTabBar::tab:hover:!selected {
    background-color: #3a3a3a;
}

QTextEdit, QPlainTextEdit {
    background-color: #1e1e1e;
    border: 1px solid #3c3c3c;
    font-family: 'Monospace', 'Courier New';
    font-size: 11px;
    color: #d4d4d4;
}

QLabel#title {
    font-size: 18px;
    font-weight: bold;
    color: #0d7377;
    padding: 10px;
}

QLabel#status {
    color: #888888;
    font-style: italic;
}

QGroupBox {
    border: 1px solid #3c3c3c;
    border-radius: 5px;
    margin-top: 10px;
    font-weight: bold;
    color: #0d7377;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
}

QComboBox {
    background-color: #3c3c3c;
    border: 1px solid #555555;
    border-radius: 3px;
    padding: 5px;
    min-width: 150px;
}

QComboBox:hover {
    border: 1px solid #0d7377;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background-color: #252526;
    selection-background-color: #094771;
}

QProgressBar {
    border: 1px solid #3c3c3c;
    border-radius: 4px;
    text-align: center;
    background-color: #252526;
}

QProgressBar::chunk {
    background-color: #0d7377;
    border-radius: 3px;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
}

QRadioButton {
    spacing: 8px;
}

QSplitter::handle {
    background-color: #3c3c3c;
    width: 3px;
}
"""

# Colori per log messaggi
LOG_COLORS = {
    'INFO': '#888888',
    'OK': '#27ae60',
    'WARN': '#f39c12',
    'ERROR': '#e74c3c',
    'SUCCESS': '#2ecc71',
    'DEBUG': '#3498db',
    'CAPTURE': '#9b59b6',
    'ATTACK': '#e67e22',
}
