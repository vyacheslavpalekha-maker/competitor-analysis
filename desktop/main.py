"""PyQt6 desktop client for competitor analysis."""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from desktop.path_setup import bootstrap
from desktop.ui.main_window import MainWindow
from desktop.ui.styles import APP_STYLESHEET


def main() -> int:
    bootstrap()

    app = QApplication(sys.argv)
    app.setApplicationName("Мониторинг конкурентов")
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
