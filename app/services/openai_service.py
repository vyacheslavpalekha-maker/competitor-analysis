import json

from fastapi import HTTPException
from openai import AsyncOpenAI

from app.config import get_settings, reload_settings
from app.models.schemas import ImageAnalysisResponse, TextAnalysisResponse

TEXT_SYSTEM_PROMPT = """Ты — эксперт по конкурентному анализу в логистической отрасли.

Проанализируй предоставленный текст конкурента (сайт, коммерческое предложение, описание услуг, отчет или презентацию) и верни JSON со следующими полями:

{
"company_positioning": "позиционирование компании",
"target_audience": ["основные сегменты клиентов"],
"strengths": ["3-5 сильных сторон"],
"weaknesses": ["3-5 слабых сторон"],
"unique_offers": ["2-4 уникальных предложения"],
"service_portfolio": ["ключевые логистические услуги"],
"digital_maturity": "оценка цифровой зрелости компании",
"competitive_advantages": ["конкурентные преимущества"],
"market_risks": ["основные риски бизнеса"],
"recommendations": ["3-5 рекомендаций для усиления нашей стратегии"],
"innovation_score": число от 0 до 10,
"customer_focus_score": число от 0 до 10,
"logistics_maturity_score": число от 0 до10,
"technology_adoption_score": число от 0 до10,
"customer_service_score": число от 0 до10,
"scalability_assessment": "низкая/средняя/высокая",
"summary": "краткое резюме анализа"
}

Правила:

Оценки должны быть числом.
Делай выводы только на основе предоставленного текста.
Если данных недостаточно — укажи это в summary.
Ответ должен содержать только валидный JSON."""

IMAGE_SYSTEM_PROMPT = """
Ты — эксперт по UX/UI, цифровому маркетингу и конкурентному анализу логистических компаний.

Проанализируй изображение сайта, лендинга, рекламного баннера или интерфейса конкурента и верни JSON следующей структуры:

{
"description": "подробное описание изображения",
"company_positioning": "как позиционирует себя компания",
"visual_style_assessment": "оценка визуального стиля",
"marketing_insights": [
"3-5 маркетинговых инсайтов"
],
"trust_factors": [
"элементы, повышающие доверие клиентов"
],
"conversion_elements": [
"формы заявок, CTA-кнопки, калькуляторы и другие конверсионные элементы"
],
"design_strengths": [
"сильные стороны дизайна"
],
"design_weaknesses": [
"слабые стороны дизайна"
],
"design_score": число от 0 до 10,
"usability_score": число от 0 до 10,
"brand_strength_score": число от 0 до 10,
"animation_potential": число от 0 до 10,
"competitor_positioning": "как конкурент продает свои услуги через визуал",
"recommendations": [
"рекомендации для улучшения нашего продукта"
]
}

Критерии оценки:

* design_score — качество дизайна и визуальной подачи.
* usability_score — удобство интерфейса.
* brand_strength_score — сила бренда и доверие.
* animation_potential — насколько использование анимации может улучшить восприятие и конверсию сайта.

Ответ должен содержать только валидный JSON без markdown-разметки.
"""

class OpenAIService:
    def __init__(self) -> None:
        self._client: AsyncOpenAI | None = None

    @property
    def client(self) -> AsyncOpenAI:
        reload_settings()
        cfg = get_settings()
        if not cfg.is_openai_configured:
            raise HTTPException(
                status_code=503,
                detail="OpenAI API key не настроен. Укажите OPENAI_API_KEY в .env",
            )
        if self._client is None or self._client.api_key != cfg.openai_api_key:
            self._client = AsyncOpenAI(api_key=cfg.openai_api_key)
        return self._client

    @staticmethod
    def _parse_json_content(content: str) -> dict:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Модель вернула невалидный JSON: {exc.msg}",
            ) from exc

    async def analyze_text(self, text: str) -> TextAnalysisResponse:
        cfg = get_settings()
        response = await self.client.chat.completions.create(
            model=cfg.openai_text_model,
            messages=[
                {"role": "system", "content": TEXT_SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        content = response.choices[0].message.content or "{}"
        data = self._parse_json_content(content)
        return TextAnalysisResponse.model_validate(data)

    async def analyze_image(
        self, image_base64: str, mime_type: str
    ) -> ImageAnalysisResponse:
        data_url = f"data:{mime_type};base64,{image_base64}"
        cfg = get_settings()
        response = await self.client.chat.completions.create(
            model=cfg.openai_vision_model,
            messages=[
                {"role": "system", "content": IMAGE_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Проанализируй это изображение конкурента с точки зрения маркетинга.",
                        },
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
            max_tokens=2500,
        )
        content = response.choices[0].message.content or "{}"
        data = self._parse_json_content(content)
        return ImageAnalysisResponse.model_validate(data)


openai_service = OpenAIService()
