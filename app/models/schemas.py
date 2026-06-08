from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Конкурентный текст для анализа")


class TextAnalysisResponse(BaseModel):
    company_positioning: str
    target_audience: list[str]
    strengths: list[str]
    weaknesses: list[str]
    unique_offers: list[str]
    service_portfolio: list[str]
    digital_maturity: str
    competitive_advantages: list[str]
    market_risks: list[str]
    recommendations: list[str]
    innovation_score: float = Field(ge=0, le=10)
    customer_focus_score: float = Field(ge=0, le=10)
    logistics_maturity_score: float = Field(ge=0, le=10)
    technology_adoption_score: float = Field(ge=0, le=10)
    customer_service_score: float = Field(ge=0, le=10)
    scalability_assessment: str
    summary: str


class ImageAnalysisRequest(BaseModel):
    image_base64: str = Field(..., description="Изображение в формате base64")
    mime_type: str = Field(default="image/jpeg", description="MIME-тип изображения")


class ImageAnalysisResponse(BaseModel):
    description: str
    company_positioning: str
    visual_style_assessment: str
    marketing_insights: list[str]
    trust_factors: list[str]
    conversion_elements: list[str]
    design_strengths: list[str]
    design_weaknesses: list[str]
    design_score: float = Field(ge=0, le=10)
    usability_score: float = Field(ge=0, le=10)
    brand_strength_score: float = Field(ge=0, le=10)
    animation_potential: float = Field(ge=0, le=10)
    competitor_positioning: str
    recommendations: list[str]


class ParseDemoRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL страницы конкурента")


class ParsedPageData(BaseModel):
    url: str
    title: str | None = None
    h1: str | None = None
    meta_description: str | None = None
    headings: list[str] = Field(default_factory=list)
    page_text_preview: str = ""
    text_length: int = 0
    screenshot_captured: bool = True


class ParseDemoResponse(BaseModel):
    parsed: ParsedPageData
    text_analysis: TextAnalysisResponse
    visual_analysis: ImageAnalysisResponse
    screenshot_base64: str | None = None


class HistoryEntry(BaseModel):
    id: str
    type: Literal["text", "image", "parse"]
    timestamp: datetime
    input_preview: str
    result: dict[str, Any]


class HistoryResponse(BaseModel):
    entries: list[HistoryEntry]
    total: int
