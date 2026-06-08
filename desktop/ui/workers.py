"""Background workers for async backend calls."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from PyQt6.QtCore import QThread, pyqtSignal

T = TypeVar("T")


class AsyncWorker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, coro_factory: Callable[[], Awaitable[T]]) -> None:
        super().__init__()
        self._coro_factory = coro_factory

    def run(self) -> None:
        try:
            result = asyncio.run(self._coro_factory())
            self.finished.emit(result)
        except Exception as exc:
            self.error.emit(str(exc))
