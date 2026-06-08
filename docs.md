# Документация — Мониторинг конкурентов

## Структура проекта

```
Competitor analysis/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI-приложение, CORS, статика
│   ├── config.py               # Переменные окружения (Pydantic Settings)
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Request/Response модели
│   ├── routers/
│   │   ├── __init__.py
│   │   └── api.py              # Все REST-эндпоинты
│   └── services/
│       ├── __init__.py
│       ├── openai_service.py   # Интеграция с OpenAI (текст + vision)
│       ├── parser_service.py   # HTTP-парсинг веб-страниц
│       └── history_service.py  # Персистентная история (history.json)
├── static/
│   ├── index.html              # Главная страница UI
│   ├── style.css               # Стили
│   └── app.js                  # Клиентская логика
├── history.json                # Создаётся автоматически при первом запросе
├── .env                        # Секреты (не коммитить)
├── .env.example
├── requirements.txt
├── README.md
└── docs.md
```

### Модули

| Модуль | Назначение |
|--------|------------|
| `config.py` | Загрузка `OPENAI_API_KEY`, моделей, пути к history |
| `schemas.py` | Валидация входных/выходных данных |
| `openai_service.py` | Промпты и вызовы Chat Completions API |
| `parser_service.py` | GET-запрос к URL, извлечение title/h1/p |
| `history_service.py` | CRUD для последних 10 записей |
| `api.py` | Маршрутизация HTTP-запросов |

---

## API

Базовый URL: `http://localhost:8000`

Все ответы — JSON. Ошибки возвращаются с HTTP-кодом 4xx/5xx и полем `detail`.

### GET /health

Проверка работоспособности сервера.

**Ответ:**
```json
{ "status": "ok" }
```

---

### POST /analyze_text

Анализ конкурентного текста.

**Тело запроса:**
```json
{
  "text": "Наш конкурент предлагает бесплатную доставку за 24 часа..."
}
```

**Ответ:**
```json
{
  "strengths": ["Быстрая доставка", "Чёткое УТП"],
  "weaknesses": ["Нет информации о гарантии"],
  "unique_offers": ["Доставка за 24 часа бесплатно"],
  "recommendations": ["Добавить гарантию возврата", "..."],
  "summary": "Конкурент фокусируется на скорости доставки..."
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/analyze_text \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"Текст конкурента для анализа\"}"
```

---

### POST /analyze_image

Анализ изображения конкурента (баннер, сайт, упаковка).

**Формат:** `multipart/form-data`

| Поле | Тип | Описание |
|------|-----|----------|
| `file` | file | Файл изображения (JPEG, PNG, WebP, GIF) |

**Ответ:**
```json
{
  "description": "Яркий баннер с минималистичным дизайном...",
  "marketing_insights": [
    "Использование контрастных цветов привлекает внимание",
    "CTA-кнопка выделена акцентным цветом"
  ],
  "visual_style_assessment": "Современный flat-дизайн с акцентом на премиальность",
  "competitor_positioning": "Позиционируется как премиальный бренд для молодой аудитории"
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/analyze_image \
  -F "file=@banner.jpg"
```

---

### POST /analyze_image_base64

Альтернативный эндпоинт для base64-изображений (form-data).

| Поле | Тип | Описание |
|------|-----|----------|
| `image_base64` | string | Base64-кодированное изображение |
| `mime_type` | string | MIME-тип (по умолчанию `image/jpeg`) |

---

### POST /parse_demo

Демо-парсинг внешнего URL: HTTP-запрос → извлечение title, h1, первого абзаца → анализ моделью.

**Тело запроса:**
```json
{
  "url": "https://example.com"
}
```

**Ответ:**
```json
{
  "parsed": {
    "url": "https://example.com",
    "title": "Example Domain",
    "h1": "Example Domain",
    "first_paragraph": "This domain is for use in illustrative examples..."
  },
  "analysis": {
    "strengths": ["..."],
    "weaknesses": ["..."],
    "unique_offers": ["..."],
    "recommendations": ["..."],
    "summary": "..."
  }
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/parse_demo \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://example.com\"}"
```

**Ограничения демо-парсера:**
- Только публичные HTTP/HTTPS страницы
- Timeout 15 секунд
- Извлекаются: `<title>`, первый `<h1>`, первый `<p>` длиннее 30 символов
- Не обходит JavaScript-рендеринг (SPA-сайты могут вернуть пустые данные)

---

### GET /history

Возвращает последние 10 запросов из `history.json`.

**Ответ:**
```json
{
  "entries": [
    {
      "id": "uuid",
      "type": "text",
      "timestamp": "2026-06-05T12:00:00Z",
      "input_preview": "Текст конкурента...",
      "result": { "...": "..." }
    }
  ],
  "total": 1
}
```

**cURL:**
```bash
curl http://localhost:8000/history
```

---

## Мультимодальные функции

### Текстовый анализ

1. Пользователь отправляет текст конкурента (реклама, описание, слоган).
2. Backend формирует system-prompt с инструкцией вернуть структурированный JSON.
3. Модель `gpt-4o-mini` (настраивается) анализирует текст.
4. Ответ валидируется через Pydantic и сохраняется в историю.

**Поля анализа:**
- `strengths` — сильные стороны конкурента
- `weaknesses` — слабые стороны
- `unique_offers` — уникальные предложения / УТП
- `recommendations` — рекомендации для улучшения своей стратегии
- `summary` — краткое резюме

### Анализ изображений

1. Пользователь загружает изображение через UI или multipart API.
2. Изображение кодируется в base64 data URL.
3. Модель `gpt-4o` (vision) получает изображение + текстовый промпт.
4. Модель возвращает JSON с маркетинговой аналитикой.

**Поля анализа:**
- `description` — что изображено
- `marketing_insights` — маркетинговые выводы
- `visual_style_assessment` — оценка визуального стиля
- `competitor_positioning` — позиционирование через визуал

### Парсинг + анализ (демо)

1. Backend делает HTTP GET к указанному URL.
2. BeautifulSoup извлекает метаданные страницы.
3. Извлечённые данные объединяются в текст и передаются в текстовый анализ.
4. Возвращается и сырые данные парсинга, и AI-анализ.

---

## Конфигурация OpenAI

| Переменная | По умолчанию | Назначение |
|------------|--------------|------------|
| `OPENAI_API_KEY` | — | API-ключ OpenAI (обязательно) |
| `OPENAI_TEXT_MODEL` | `gpt-4o-mini` | Модель для текстового анализа |
| `OPENAI_VISION_MODEL` | `gpt-4o` | Модель для анализа изображений |
| `HISTORY_FILE` | `history.json` | Путь к файлу истории |
| `HISTORY_MAX_ENTRIES` | `10` | Максимум записей в истории |

---

## Веб-интерфейс

Доступен по адресу `http://localhost:8000/`.

**Вкладки:**
- **Текст** — textarea + кнопка анализа
- **Изображение** — drag-and-drop загрузка + анализ
- **URL (демо)** — ввод URL + парсинг и анализ
- **История** — список последних запросов (клик — просмотр результата)

Результаты отображаются в блоке ниже формы в структурированном виде.

---

## Коды ошибок

| Код | Причина |
|-----|---------|
| 400 | Пустой текст/файл, невалидный URL |
| 502 | Модель вернула невалидный JSON |
| 503 | Не настроен `OPENAI_API_KEY` |
| 422 | Ошибка валидации Pydantic |
| 500 | Ошибка парсинга URL (сеть, timeout) |
