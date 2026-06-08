import asyncio

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from selenium.common.exceptions import TimeoutException, WebDriverException

from app.models.schemas import (
    HistoryResponse,
    ImageAnalysisResponse,
    ParseDemoRequest,
    ParseDemoResponse,
    TextAnalysisRequest,
    TextAnalysisResponse,
)
from app.services.history_service import history_service
from app.services.openai_service import openai_service
from app.services.parser_service import PageBlockedError, parser_service

router = APIRouter()


def _short_selenium_error(exc: Exception) -> str:
    message = str(exc).split("Stacktrace:", 1)[0].strip()
    if len(message) > 280:
        message = message[:280] + "..."
    return message


@router.post("/analyze_text", response_model=TextAnalysisResponse)
async def analyze_text(request: TextAnalysisRequest) -> TextAnalysisResponse:
    result = await openai_service.analyze_text(request.text)
    history_service.add(
        entry_type="text",
        input_preview=request.text,
        result=result.model_dump(),
    )
    return result


@router.post("/analyze_image", response_model=ImageAnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
) -> ImageAnalysisResponse:
    import base64

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Файл изображения пуст")

    mime_type = file.content_type or "image/jpeg"
    image_base64 = base64.b64encode(content).decode("utf-8")
    result = await openai_service.analyze_image(image_base64, mime_type)
    history_service.add(
        entry_type="image",
        input_preview=file.filename or "uploaded_image",
        result=result.model_dump(),
    )
    return result


@router.post("/analyze_image_base64", response_model=ImageAnalysisResponse)
async def analyze_image_base64(
    image_base64: str = Form(...),
    mime_type: str = Form(default="image/jpeg"),
) -> ImageAnalysisResponse:
    result = await openai_service.analyze_image(image_base64, mime_type)
    history_service.add(
        entry_type="image",
        input_preview="base64_image",
        result=result.model_dump(),
    )
    return result


@router.post("/parse_demo", response_model=ParseDemoResponse)
async def parse_demo(request: ParseDemoRequest) -> ParseDemoResponse:
    url = str(request.url)
    try:
        page = await parser_service.fetch_page(url)
    except PageBlockedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail=(
                f"Chrome не успел загрузить страницу за отведённое время. "
                f"{_short_selenium_error(exc)} "
                "Увеличьте SELENIUM_TIMEOUT в .env (например, 90)."
            ),
        ) from exc
    except WebDriverException as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Ошибка Selenium/Chrome: {_short_selenium_error(exc)} "
                "Проверьте, что Google Chrome установлен."
            ),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Ошибка запуска Chrome: {_short_selenium_error(exc)}",
        ) from exc

    analysis_text = parser_service.build_analysis_text(page.parsed, page.page_text)
    text_analysis, visual_analysis = await asyncio.gather(
        openai_service.analyze_text(analysis_text),
        openai_service.analyze_image(page.screenshot_base64, "image/png"),
    )

    result = ParseDemoResponse(
        parsed=page.parsed,
        text_analysis=text_analysis,
        visual_analysis=visual_analysis,
        screenshot_base64=page.screenshot_base64,
    )
    history_payload = result.model_dump()
    history_payload.pop("screenshot_base64", None)
    history_service.add(
        entry_type="parse",
        input_preview=url,
        result=history_payload,
    )
    return result


@router.get("/history", response_model=HistoryResponse)
async def get_history() -> HistoryResponse:
    entries = history_service.get_all()
    return HistoryResponse(entries=entries, total=len(entries))
