from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routers import api

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="Мониторинг конкурентов",
    description="MVP ассистента для мультимодального анализа конкурентов",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router, tags=["analysis"])

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def root() -> FileResponse:
    index = STATIC_DIR / "index.html"
    return FileResponse(index)


@app.get("/health")
async def health() -> dict[str, str | bool]:
    from app.config import reload_settings

    cfg = reload_settings()
    return {
        "status": "ok",
        "openai_configured": cfg.is_openai_configured,
    }
