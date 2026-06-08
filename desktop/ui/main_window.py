from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from desktop.services import backend
from desktop.ui.result_renderer import (
    render_image_analysis,
    render_parse_demo,
    render_text_analysis,
)
from desktop.ui.workers import AsyncWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Мониторинг конкурентов")
        self.resize(980, 820)
        self._worker: AsyncWorker | None = None
        self._history_entries: list[dict[str, Any]] = []
        self._image_path: Path | None = None

        self._build_ui()
        self._check_openai_config()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(20, 20, 20, 12)
        root.setSpacing(16)

        header = QHBoxLayout()
        icon = QLabel("📊")
        icon.setStyleSheet("font-size: 32px;")
        title_box = QVBoxLayout()
        title = QLabel("Мониторинг конкурентов")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Мультимодальный AI-ассистент для анализа конкурентов")
        subtitle.setObjectName("subtitleLabel")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addWidget(icon)
        header.addLayout(title_box)
        header.addStretch()
        root.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_text_tab(), "Текст")
        self.tabs.addTab(self._build_image_tab(), "Изображение")
        self.tabs.addTab(self._build_url_tab(), "URL (демо)")
        self.tabs.addTab(self._build_history_tab(), "История")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self.tabs)

        results_label = QLabel("Результаты анализа")
        results_label.setObjectName("sectionLabel")
        root.addWidget(results_label)

        self.results_browser = QTextBrowser()
        self.results_browser.setOpenExternalLinks(True)
        self.results_browser.setPlaceholderText("Результаты анализа появятся здесь")
        self.results_browser.setMinimumHeight(280)
        root.addWidget(self.results_browser, stretch=1)

        footer = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        self.status_label = QLabel("Powered by OpenAI · PyQt6 Desktop")
        self.status_label.setObjectName("statusBarLabel")
        footer.addWidget(self.status_label)
        footer.addStretch()
        footer.addWidget(self.progress)
        root.addLayout(footer)

    def _build_text_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        label = QLabel("Текст конкурента")
        label.setObjectName("sectionLabel")
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Вставьте рекламный текст, описание продукта, слоган или контент с сайта конкурента..."
        )
        self.text_input.setMinimumHeight(180)

        self.btn_analyze_text = QPushButton("Проанализировать текст")
        self.btn_analyze_text.clicked.connect(self._on_analyze_text)

        layout.addWidget(label)
        layout.addWidget(self.text_input)
        layout.addWidget(self.btn_analyze_text)
        layout.addStretch()
        return widget

    def _build_image_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        label = QLabel("Изображение конкурента")
        label.setObjectName("sectionLabel")

        self.image_preview = QLabel("Перетащите изображение или нажмите «Выбрать файл»")
        self.image_preview.setObjectName("imagePreview")
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setWordWrap(True)

        btn_row = QHBoxLayout()
        self.btn_browse_image = QPushButton("Выбрать файл")
        self.btn_browse_image.setObjectName("ghostButton")
        self.btn_browse_image.clicked.connect(self._on_browse_image)
        btn_row.addWidget(self.btn_browse_image)
        btn_row.addStretch()

        self.btn_analyze_image = QPushButton("Проанализировать изображение")
        self.btn_analyze_image.setEnabled(False)
        self.btn_analyze_image.clicked.connect(self._on_analyze_image)

        layout.addWidget(label)
        layout.addWidget(self.image_preview)
        layout.addLayout(btn_row)
        layout.addWidget(self.btn_analyze_image)
        layout.addStretch()
        return widget

    def _build_url_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        label = QLabel("URL страницы конкурента")
        label.setObjectName("sectionLabel")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")

        self.btn_parse_url = QPushButton("Открыть в Chrome и проанализировать")
        self.btn_parse_url.clicked.connect(self._on_parse_url)

        layout.addWidget(label)
        layout.addWidget(self.url_input)
        layout.addWidget(self.btn_parse_url)
        layout.addStretch()
        return widget

    def _build_history_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Последние запросы")
        title.setObjectName("sectionLabel")
        self.btn_refresh_history = QPushButton("Обновить")
        self.btn_refresh_history.setObjectName("ghostButton")
        self.btn_refresh_history.clicked.connect(self.load_history)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.btn_refresh_history)

        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self._on_history_item_clicked)

        layout.addLayout(header)
        layout.addWidget(self.history_list)
        return widget

    def _check_openai_config(self) -> None:
        if not backend.is_openai_configured():
            QMessageBox.warning(
                self,
                "OpenAI не настроен",
                "Укажите OPENAI_API_KEY в файле .env в корне проекта "
                "(рядом с исполняемым файлом после сборки).",
            )

    def _on_tab_changed(self, index: int) -> None:
        if self.tabs.tabText(index) == "История":
            self.load_history()

    def _set_busy(self, busy: bool) -> None:
        self.progress.setVisible(busy)
        self.tabs.setEnabled(not busy)
        self.results_browser.setEnabled(not busy)

    def _run_worker(
        self,
        coro_factory,
        on_success,
        buttons: list[QPushButton] | None = None,
    ) -> None:
        if self._worker and self._worker.isRunning():
            return

        if buttons:
            for btn in buttons:
                btn.setEnabled(False)

        self._set_busy(True)
        self.status_label.setText("Выполняется анализ...")

        worker = AsyncWorker(coro_factory)
        self._worker = worker

        def cleanup() -> None:
            self._set_busy(False)
            self.status_label.setText("Powered by OpenAI · PyQt6 Desktop")
            if buttons:
                for btn in buttons:
                    btn.setEnabled(True)
            self._worker = None

        def on_finished(result: object) -> None:
            cleanup()
            on_success(result)

        def on_error(message: str) -> None:
            cleanup()
            QMessageBox.critical(self, "Ошибка", message)

        worker.finished.connect(on_finished)
        worker.error.connect(on_error)
        worker.start()

    def _on_analyze_text(self) -> None:
        text = self.text_input.toPlainText().strip()
        if not text:
            QMessageBox.information(self, "Подсказка", "Введите текст для анализа")
            return

        self._run_worker(
            lambda: backend.analyze_text(text),
            lambda data: self.results_browser.setHtml(render_text_analysis(data)),
            buttons=[self.btn_analyze_text],
        )

    def _on_browse_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Изображения (*.png *.jpg *.jpeg *.webp *.gif *.bmp);;Все файлы (*.*)",
        )
        if path:
            self._set_image_path(Path(path))

    def _set_image_path(self, path: Path) -> None:
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            QMessageBox.warning(self, "Ошибка", "Выберите файл изображения")
            return

        self._image_path = path
        scaled = pixmap.scaled(
            640,
            260,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.image_preview.setPixmap(scaled)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.btn_analyze_image.setEnabled(True)

    def _on_analyze_image(self) -> None:
        if not self._image_path:
            QMessageBox.information(self, "Подсказка", "Выберите изображение")
            return

        path = self._image_path
        self._run_worker(
            lambda: backend.analyze_image_file(path),
            lambda data: self.results_browser.setHtml(render_image_analysis(data)),
            buttons=[self.btn_analyze_image],
        )

    def _on_parse_url(self) -> None:
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.information(self, "Подсказка", "Введите URL")
            return

        self._run_worker(
            lambda: backend.parse_url(url),
            lambda data: self.results_browser.setHtml(render_parse_demo(data)),
            buttons=[self.btn_parse_url],
        )

    def load_history(self) -> None:
        try:
            data = backend.get_history()
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", str(exc))
            return

        self._history_entries = data.get("entries", [])
        self.history_list.clear()

        if not self._history_entries:
            item = QListWidgetItem("История пуста")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.history_list.addItem(item)
            return

        for entry in self._history_entries:
            entry_type = entry.get("type", "text")
            icon = {"text": "📝 Текст", "image": "🖼️ Изображение", "parse": "🔗 URL"}.get(
                entry_type, entry_type
            )
            ts = entry.get("timestamp", "")
            try:
                dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
                ts_label = dt.astimezone().strftime("%d.%m.%Y %H:%M")
            except ValueError:
                ts_label = str(ts)

            preview = entry.get("input_preview", "")
            text = f"{icon}  ·  {ts_label}\n{preview}"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, entry.get("id"))
            self.history_list.addItem(item)

    def _on_history_item_clicked(self, item: QListWidgetItem) -> None:
        entry_id = item.data(Qt.ItemDataRole.UserRole)
        if not entry_id:
            return

        entry = next((e for e in self._history_entries if e.get("id") == entry_id), None)
        if not entry:
            return

        entry_type = entry.get("type")
        result = entry.get("result") or {}

        if entry_type == "parse":
            html = render_parse_demo(result)
        elif entry_type == "image":
            html = render_image_analysis(result)
        else:
            html = render_text_analysis(result)

        self.results_browser.setHtml(html)
