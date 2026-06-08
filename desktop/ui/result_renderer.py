"""HTML rendering for analysis results (mirrors static/app.js)."""

from __future__ import annotations

import html
from typing import Any


def _escape(value: Any) -> str:
    return html.escape(str(value))


def _render_list(title: str, items: list[Any] | None) -> str:
    if not items:
        return ""
    items_html = "".join(f"<li>{_escape(item)}</li>" for item in items)
    return f"<h3>{_escape(title)}</h3><ul>{items_html}</ul>"


def _render_scores(scores: dict[str, float | None]) -> str:
    entries = [(label, value) for label, value in scores.items() if value is not None]
    if not entries:
        return ""

    rows = []
    for label, value in entries:
        width = min(max(float(value) * 10, 0), 100)
        rows.append(
            f"""
            <div class="score-item">
              <span class="score-label">{_escape(label)}</span>
              <div class="score-bar"><div class="score-fill" style="width:{width:.0f}%"></div></div>
              <span class="score-value">{_escape(value)}/10</span>
            </div>
            """
        )
    return f"<h3>Оценки</h3><div class='scores'>{''.join(rows)}</div>"


def render_text_analysis(data: dict[str, Any]) -> str:
    body = f"""
    <div class="result-card">
      <span class="tag">Анализ текста</span>
      <h2>Конкурентный анализ</h2>
      <h3>Резюме</h3>
      <p>{_escape(data.get('summary', ''))}</p>
      <h3>Позиционирование</h3>
      <p>{_escape(data.get('company_positioning', ''))}</p>
      {_render_list('Целевая аудитория', data.get('target_audience'))}
      {_render_list('Сильные стороны', data.get('strengths'))}
      {_render_list('Слабые стороны', data.get('weaknesses'))}
      {_render_list('Уникальные предложения', data.get('unique_offers'))}
      {_render_list('Портфель услуг', data.get('service_portfolio'))}
      <h3>Цифровая зрелость</h3>
      <p>{_escape(data.get('digital_maturity', ''))}</p>
      {_render_list('Конкурентные преимущества', data.get('competitive_advantages'))}
      {_render_list('Рыночные риски', data.get('market_risks'))}
      {_render_list('Рекомендации', data.get('recommendations'))}
      {_render_scores({
          'Инновации': data.get('innovation_score'),
          'Клиентоориентированность': data.get('customer_focus_score'),
          'Зрелость логистики': data.get('logistics_maturity_score'),
          'Внедрение технологий': data.get('technology_adoption_score'),
          'Клиентский сервис': data.get('customer_service_score'),
      })}
      <h3>Масштабируемость</h3>
      <p>{_escape(data.get('scalability_assessment', ''))}</p>
    </div>
    """
    return wrap_document(body)


def render_image_analysis(data: dict[str, Any]) -> str:
    body = f"""
    <div class="result-card">
      <span class="tag">Анализ изображения</span>
      <h2>Визуальный анализ конкурента</h2>
      <h3>Описание</h3>
      <p>{_escape(data.get('description', ''))}</p>
      <h3>Позиционирование компании</h3>
      <p>{_escape(data.get('company_positioning', ''))}</p>
      <h3>Оценка визуального стиля</h3>
      <p>{_escape(data.get('visual_style_assessment', ''))}</p>
      {_render_list('Маркетинговые инсайты', data.get('marketing_insights'))}
      {_render_list('Факторы доверия', data.get('trust_factors'))}
      {_render_list('Конверсионные элементы', data.get('conversion_elements'))}
      {_render_list('Сильные стороны дизайна', data.get('design_strengths'))}
      {_render_list('Слабые стороны дизайна', data.get('design_weaknesses'))}
      {_render_scores({
          'Дизайн': data.get('design_score'),
          'Юзабилити': data.get('usability_score'),
          'Сила бренда': data.get('brand_strength_score'),
          'Потенциал анимации': data.get('animation_potential'),
      })}
      <h3>Позиционирование через визуал</h3>
      <p>{_escape(data.get('competitor_positioning', ''))}</p>
      {_render_list('Рекомендации', data.get('recommendations'))}
    </div>
    """
    return wrap_document(body)


def render_parse_demo(data: dict[str, Any]) -> str:
    parsed = data.get("parsed") or {}
    text_analysis = data.get("text_analysis") or data.get("analysis") or {}
    screenshot = data.get("screenshot_base64")
    screenshot_html = ""
    if screenshot:
        screenshot_html = (
            f'<div class="screenshot-preview">'
            f'<img src="data:image/png;base64,{screenshot}" alt="Скриншот страницы">'
            f"</div>"
        )

    headings = parsed.get("headings") or []
    preview = parsed.get("page_text_preview") or parsed.get("first_paragraph") or "—"

    inner_text = render_text_analysis(text_analysis)
    inner_text = inner_text.replace("<html>", "").replace("</html>", "")
    inner_text = inner_text.replace("<head></head><body>", "").replace("</body>", "")

    visual_block = ""
    if data.get("visual_analysis"):
        inner_visual = render_image_analysis(data["visual_analysis"])
        inner_visual = inner_visual.replace("<html>", "").replace("</html>", "")
        inner_visual = inner_visual.replace("<head></head><body>", "").replace("</body>", "")
        visual_block = f"<h2>Визуальный анализ (скриншот)</h2>{inner_visual}"

    body = f"""
    <div class="result-card">
      <span class="tag">Парсинг URL (Selenium + Chrome)</span>
      <h2>Данные со страницы</h2>
      {screenshot_html}
      <dl class="parsed-block">
        <dt>URL</dt><dd>{_escape(parsed.get('url', '—'))}</dd>
        <dt>Title</dt><dd>{_escape(parsed.get('title') or '—')}</dd>
        <dt>H1</dt><dd>{_escape(parsed.get('h1') or '—')}</dd>
        <dt>Meta description</dt><dd>{_escape(parsed.get('meta_description') or '—')}</dd>
        <dt>Объём текста</dt><dd>{_escape(parsed.get('text_length', 0))} символов</dd>
      </dl>
      {_render_list('Заголовки', headings)}
      <h3>Фрагмент текста страницы</h3>
      <p class="page-text-preview">{_escape(preview)}</p>
      <h2>Текстовый анализ</h2>
      {inner_text}
      {visual_block}
    </div>
    """
    return wrap_document(body)


def wrap_document(body: str) -> str:
    return f"""
    <html>
    <head>
    <style>{RESULT_STYLES}</style>
    </head>
    <body>{body}</body>
    </html>
    """


RESULT_STYLES = """
body {
  font-family: 'Segoe UI', sans-serif;
  color: #e8eaef;
  background: #0f1117;
  line-height: 1.6;
  margin: 0;
  padding: 8px;
}
.result-card { background: #1a1d27; border: 1px solid #2e3344; border-radius: 12px; padding: 20px; margin-bottom: 12px; }
.tag { display: inline-block; background: #6366f1; color: white; font-size: 12px; padding: 4px 10px; border-radius: 999px; margin-bottom: 12px; }
h2 { font-size: 20px; margin: 16px 0 8px; }
h3 { font-size: 15px; margin: 14px 0 6px; color: #c4c9d9; }
p, dd { color: #e8eaef; margin: 0 0 8px; }
ul { margin: 0 0 12px 20px; }
li { margin-bottom: 4px; }
.parsed-block { display: grid; grid-template-columns: 140px 1fr; gap: 6px 12px; margin: 12px 0; }
.parsed-block dt { color: #8b92a8; font-weight: 600; }
.page-text-preview { background: #242836; padding: 12px; border-radius: 8px; white-space: pre-wrap; }
.screenshot-preview img { max-width: 100%; border-radius: 8px; border: 1px solid #2e3344; }
.scores { display: flex; flex-direction: column; gap: 8px; margin: 8px 0 12px; }
.score-item { display: grid; grid-template-columns: 180px 1fr 48px; gap: 8px; align-items: center; }
.score-label { color: #8b92a8; font-size: 13px; }
.score-bar { background: #242836; border-radius: 999px; height: 8px; overflow: hidden; }
.score-fill { background: #6366f1; height: 100%; border-radius: 999px; }
.score-value { font-size: 13px; text-align: right; }
"""
