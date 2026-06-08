"""Desktop wrappers around shared app services (same logic as FastAPI routes)."""

from __future__ import annotations

import asyncio
import base64
import mimetypes
from pathlib import Path
from typing import Any

from fastapi import HTTPException
from selenium.common.exceptions import TimeoutException, WebDriverException

from app.services.history_service import history_service
from app.services.openai_service import openai_service
from app.services.parser_service import PageBlockedError, parser_service


def _http_error(exc: HTTPException) -> RuntimeError:
    detail = exc.detail
    if isinstance(detail, list):
        message = "; ".join(str(item) for item in detail)
    else:
        message = str(detail)
    return RuntimeError(message)


def _short_selenium_error(exc: Exception) -> str:
    message = str(exc).split("Stacktrace:", 1)[0].strip()
    if len(message) > 280:
        message = message[:280] + "..."
    return message


async def analyze_text(text: str) -> dict[str, Any]:
    try:
        result = await openai_service.analyze_text(text)
    except HTTPException as exc:
        raise _http_error(exc) from exc

    history_service.add(
        entry_type="text",
        input_preview=text,
        result=result.model_dump(),
    )
    return result.model_dump()


async def analyze_image_file(path: Path) -> dict[str, Any]:
    content = path.read_bytes()
    if not content:
        raise ValueError("Файл изображения пуст")

    mime_type = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    image_base64 = base64.b64encode(content).decode("utf-8")

    try:
        result = await openai_service.analyze_image(image_base64, mime_type)
    except HTTPException as exc:
        raise _http_error(exc) from exc

    history_service.add(
        entry_type="image",
        input_preview=path.name,
        result=result.model_dump(),
    )
    return result.model_dump()


async def parse_url(url: str) -> dict[str, Any]:
    try:
        page = await parser_service.fetch_page(url)
    except PageBlockedError as exc:
        raise RuntimeError(str(exc)) from exc
    except TimeoutException as exc:
        raise RuntimeError(
            "Chrome не успел загрузить страницу за отведённое время. "
            f"{_short_selenium_error(exc)} "
            "Увеличьте SELENIUM_TIMEOUT в .env (например, 90)."
        ) from exc
    except WebDriverException as exc:
        raise RuntimeError(
            f"Ошибка Selenium/Chrome: {_short_selenium_error(exc)} "
            "Проверьте, что Google Chrome установлен."
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            f"Ошибка запуска Chrome: {_short_selenium_error(exc)}"
        ) from exc

    analysis_text = parser_service.build_analysis_text(page.parsed, page.page_text)
    text_analysis, visual_analysis = await asyncio.gather(
        openai_service.analyze_text(analysis_text),
        openai_service.analyze_image(page.screenshot_base64, "image/png"),
    )

    payload = {
        "parsed": page.parsed.model_dump(),
        "text_analysis": text_analysis.model_dump(),
        "visual_analysis": visual_analysis.model_dump(),
        "screenshot_base64": page.screenshot_base64,
    }

    history_payload = dict(payload)
    history_payload.pop("screenshot_base64", None)
    history_service.add(
        entry_type="parse",
        input_preview=url,
        result=history_payload,
    )
    return payload


def get_history() -> dict[str, Any]:
    entries = history_service.get_all()
    return {
        "entries": [entry.model_dump(mode="json") for entry in entries],
        "total": len(entries),
    }


def is_openai_configured() -> bool:
    from app.config import reload_settings

    return reload_settings().is_openai_configured
