APP_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #0f1117;
    color: #e8eaef;
    font-family: "Segoe UI", sans-serif;
    font-size: 14px;
}

QLabel#titleLabel {
    font-size: 22px;
    font-weight: 700;
}

QLabel#subtitleLabel {
    color: #8b92a8;
    font-size: 13px;
}

QTabWidget::pane {
    border: 1px solid #2e3344;
    border-radius: 12px;
    background: #1a1d27;
    top: -1px;
}

QTabBar::tab {
    background: #1a1d27;
    color: #8b92a8;
    border: 1px solid #2e3344;
    border-bottom: none;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 10px 18px;
    margin-right: 6px;
    font-weight: 500;
}

QTabBar::tab:selected {
    background: #242836;
    color: #e8eaef;
    border-color: #6366f1;
}

QTabBar::tab:hover:!selected {
    color: #c4c9d9;
}

QTextEdit, QLineEdit, QListWidget {
    background: #242836;
    border: 1px solid #2e3344;
    border-radius: 10px;
    padding: 10px;
    color: #e8eaef;
    selection-background-color: #6366f1;
}

QTextEdit:focus, QLineEdit:focus {
    border-color: #6366f1;
}

QPushButton {
    background: #6366f1;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
}

QPushButton:hover {
    background: #818cf8;
}

QPushButton:disabled {
    background: #3f4266;
    color: #8b92a8;
}

QPushButton#ghostButton {
    background: transparent;
    border: 1px solid #2e3344;
    color: #c4c9d9;
}

QPushButton#ghostButton:hover {
    border-color: #6366f1;
    color: #e8eaef;
}

QScrollArea {
    border: none;
    background: transparent;
}

QTextBrowser {
    background: #1a1d27;
    border: 1px solid #2e3344;
    border-radius: 12px;
    padding: 8px;
}

QListWidget::item {
    background: #242836;
    border: 1px solid #2e3344;
    border-radius: 10px;
    padding: 10px;
    margin-bottom: 8px;
}

QListWidget::item:selected {
    background: #2f3450;
    border-color: #6366f1;
}

QProgressBar {
    border: none;
    border-radius: 6px;
    background: #242836;
    height: 6px;
    text-align: center;
}

QProgressBar::chunk {
    background: #6366f1;
    border-radius: 6px;
}

QLabel#sectionLabel {
    color: #c4c9d9;
    font-weight: 600;
    margin-top: 4px;
}

QLabel#imagePreview {
    background: #242836;
    border: 1px dashed #2e3344;
    border-radius: 12px;
    min-height: 180px;
}

QLabel#statusBarLabel {
    color: #8b92a8;
    font-size: 12px;
}

QLabel#placeholderLabel {
    color: #8b92a8;
    font-size: 15px;
    padding: 24px;
}
"""
