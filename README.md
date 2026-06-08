# Мониторинг конкурентов

MVP мультимодального AI-ассистента для конкурентного анализа в логистической отрасли. Приложение принимает текст, изображения или URL страницы конкурента и возвращает структурированную аналитику с помощью OpenAI GPT.

Веб-интерфейс и REST API работают на одном сервере FastAPI — отдельный фронтенд-сборщик не требуется.

---

## Содержание

- [Возможности](#возможности)
- [Архитектура](#архитектура)
- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Конфигурация](#конфигурация)
- [Запуск](#запуск)
- [Веб-интерфейс](#веб-интерфейс)
- [API](#api)
- [Структура проекта](#структура-проекта)
- [Формат ответов AI](#формат-ответов-ai)
- [История запросов](#история-запросов)
- [Устранение неполадок](#устранение-неполадок)
- [Технологии](#технологии)
- [Ограничения MVP](#ограничения-mvp)

---

## Возможности

| Режим | Описание |
|-------|----------|
| **Анализ текста** | Рекламные тексты, описания услуг, КП, фрагменты сайтов — позиционирование, сильные/слабые стороны, УТП, риски, рекомендации и числовые оценки |
| **Анализ изображений** | Баннеры, скриншоты сайтов, упаковка — UX/UI-оценка, маркетинговые инсайты, конверсионные элементы, дизайн-скоры |
| **Парсинг URL (демо)** | Selenium открывает страницу в Chrome, делает полностраничный скриншот, извлекает текст и метаданные, затем параллельно запускает текстовый и визуальный анализ |
| **История** | Последние N запросов сохраняются в JSON-файл; можно просмотреть результаты из UI |

---

## Архитектура

```mermaid
flowchart TB
    subgraph Client
        UI[static/index.html + app.js]
    end

    subgraph FastAPI
        API[routers/api.py]
        OAI[openai_service.py]
        PAR[parser_service.py]
        HIS[history_service.py]
    end

    subgraph External
        OpenAI[OpenAI API]
        Chrome[Google Chrome + Selenium]
    end

    UI -->|REST| API
    API --> OAI
    API --> PAR
    API --> HIS
    OAI --> OpenAI
    PAR --> Chrome
    HIS --> JSON[(history.json)]
```

**Поток анализа URL:**

1. Клиент отправляет `POST /parse_demo` с URL.
2. `parser_service` запускает Chrome (обычный или undetected), загружает страницу, ждёт рендер, проверяет антибот-блокировки.
3. Извлекаются title, h1, meta description, заголовки h1–h3, текст body; делается скриншот через CDP.
4. Текст страницы и скриншот параллельно отправляются в OpenAI (`gpt-4o-mini` + `gpt-4o`).
5. Результат сохраняется в историю (скриншот в history не пишется — только аналитика).

---

## Требования

| Компонент | Версия / примечание |
|-----------|---------------------|
| Python | 3.11+ |
| Google Chrome | Установлен в системе (для парсинга URL) |
| ChromeDriver | Подтягивается автоматически через Selenium 4 |
| OpenAI API key | Обязателен для всех AI-функций |
| ОС | Windows / Linux / macOS |

---

## Быстрый старт

### 1. Клонирование и виртуальное окружение

```bash
cd "Competitor analysis"
python -m venv venv
```

**Windows (PowerShell / CMD):**

```bash
venv\Scripts\activate
pip install -r requirements.txt
```

**Linux / macOS:**

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
copy .env.example .env
```

Откройте `.env` и укажите ключ OpenAI:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

Остальные параметры имеют разумные значения по умолчанию (см. [Конфигурация](#конфигурация)).

> **Важно:** файл `.env` содержит секреты — не добавляйте его в git.

### 3. Запуск сервера

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

| URL | Назначение |
|-----|------------|
| http://localhost:8000 | Веб-интерфейс |
| http://localhost:8000/docs | Swagger UI (интерактивная документация API) |
| http://localhost:8000/redoc | ReDoc |
| http://localhost:8000/health | Проверка состояния сервера |

---

## Конфигурация

Все параметры задаются в `.env` и загружаются через `pydantic-settings` (`app/config.py`).

### OpenAI

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `OPENAI_API_KEY` | — | API-ключ OpenAI (**обязательно**) |
| `OPENAI_TEXT_MODEL` | `gpt-4o-mini` | Модель для текстового анализа |
| `OPENAI_VISION_MODEL` | `gpt-4o` | Модель с поддержкой vision для изображений |

### История

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `HISTORY_FILE` | `history.json` | Путь к файлу истории (относительно корня проекта) |
| `HISTORY_MAX_ENTRIES` | `10` | Максимальное число записей (старые удаляются) |

### Selenium / Chrome (парсинг URL)

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `SELENIUM_HEADLESS` | `false` | Headless-режим Chrome. Для сайтов с антиботом лучше `false` |
| `SELENIUM_TIMEOUT` | `60` | Таймаут загрузки страницы (секунды) |
| `SELENIUM_WAIT_AFTER_LOAD_MS` | `3000` | Пауза после загрузки для JS-рендера (мс) |
| `SELENIUM_USE_UNDETECTED` | `false` | Использовать `undetected-chromedriver` для обхода простых антибот-систем |
| `CHROME_BINARY_PATH` | *(пусто)* | Путь к `chrome.exe`, если Chrome не в PATH |

**Рекомендации для парсинга:**

- Начните с `SELENIUM_HEADLESS=false` — откроется видимое окно Chrome, меньше блокировок.
- При CAPTCHA / Cloudflare попробуйте `SELENIUM_USE_UNDETECTED=true`.
- Медленные сайты: увеличьте `SELENIUM_TIMEOUT` до `90` и `SELENIUM_WAIT_AFTER_LOAD_MS` до `5000`.

---

## Запуск

### Режим разработки (с автоперезагрузкой)

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production (базовый вариант)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

> Для парсинга URL используется один экземпляр Chrome с блокировкой потока (`threading.Lock`). При нескольких workers возможны конфликты — для MVP рекомендуется `--workers 1`.

### Проверка health

```bash
curl http://localhost:8000/health
```

Пример ответа:

```json
{
  "status": "ok",
  "openai_configured": true
}
```

---

## Веб-интерфейс

Статика лежит в `static/` и отдаётся FastAPI по `/` и `/static/*`.

**Вкладки:**

| Вкладка | Действие |
|---------|----------|
| **Текст** | Textarea + кнопка «Проанализировать текст» |
| **Изображение** | Drag-and-drop или выбор файла → vision-анализ |
| **URL (демо)** | Ввод URL → Chrome + двойной AI-анализ |
| **История** | Список последних запросов; клик по записи — просмотр сохранённого результата |

Результаты отображаются в карточках ниже формы: списки, оценки по шкале 0–10, скриншот (для URL).

---

## API

Базовый URL: `http://localhost:8000`

Все ответы — JSON. Ошибки возвращают HTTP 4xx/5xx и поле `detail` (строка или массив).

### GET `/health`

Проверка работоспособности и наличия ключа OpenAI.

---

### POST `/analyze_text`

Анализ конкурентного текста.

**Content-Type:** `application/json`

**Тело запроса:**

```json
{
  "text": "Текст конкурента: описание услуг, реклама, слоган..."
}
```

**Пример cURL:**

```bash
curl -X POST http://localhost:8000/analyze_text \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"Мы доставляем грузы по всей России за 24 часа...\"}"
```

---

### POST `/analyze_image`

Анализ загруженного изображения.

**Content-Type:** `multipart/form-data`

| Поле | Тип | Описание |
|------|-----|----------|
| `file` | file | JPEG, PNG, WebP, GIF и др. |

**Пример cURL:**

```bash
curl -X POST http://localhost:8000/analyze_image \
  -F "file=@screenshot.png"
```

---

### POST `/analyze_image_base64`

Альтернатива для base64 без multipart-файла.

**Content-Type:** `multipart/form-data` (form fields)

| Поле | Тип | Описание |
|------|-----|----------|
| `image_base64` | string | Base64 без префикса `data:...` |
| `mime_type` | string | По умолчанию `image/jpeg` |

---

### POST `/parse_demo`

Парсинг URL через Selenium + параллельный текстовый и визуальный анализ.

**Content-Type:** `application/json`

**Тело запроса:**

```json
{
  "url": "https://example.com"
}
```

**Пример cURL:**

```bash
curl -X POST http://localhost:8000/parse_demo \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://example.com\"}"
```

**Ответ (сокращённо):**

```json
{
  "parsed": {
    "url": "https://example.com",
    "title": "Example Domain",
    "h1": "Example Domain",
    "meta_description": "...",
    "headings": ["Example Domain"],
    "page_text_preview": "...",
    "text_length": 1234,
    "screenshot_captured": true
  },
  "text_analysis": { "...": "..." },
  "visual_analysis": { "...": "..." },
  "screenshot_base64": "iVBORw0KGgo..."
}
```

**Коды ошибок парсинга:**

| HTTP | Причина |
|------|---------|
| 403 | Антибот заблокировал доступ (`PageBlockedError`) |
| 502 | Ошибка Selenium / Chrome не установлен |
| 504 | Таймаут загрузки страницы |

---

### GET `/history`

Последние записи из `history.json`.

**Пример ответа:**

```json
{
  "entries": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "type": "text",
      "timestamp": "2026-06-08T10:30:00Z",
      "input_preview": "Текст конкурента...",
      "result": { "...": "..." }
    }
  ],
  "total": 1
}
```

Типы записей: `text`, `image`, `parse`.

---

## Структура проекта

```
Competitor analysis/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI: CORS, статика, /health
│   ├── config.py               # Settings из .env
│   ├── models/
│   │   └── schemas.py          # Pydantic-модели запросов/ответов
│   ├── routers/
│   │   └── api.py              # REST-эндпоинты
│   └── services/
│       ├── openai_service.py   # Промпты + вызовы OpenAI API
│       ├── parser_service.py   # Selenium: Chrome, скриншот, извлечение текста
│       └── history_service.py  # CRUD history.json
├── static/
│   ├── index.html              # UI
│   ├── style.css
│   └── app.js                  # Клиент: вкладки, fetch, рендер результатов
├── history.json                # Создаётся автоматически
├── .env                        # Секреты (не коммитить)
├── .env.example                # Шаблон конфигурации
├── requirements.txt
├── docs.md                     # Дополнительная документация (может устаревать)
└── README.md
```

### Ответственность модулей

| Модуль | Назначение |
|--------|------------|
| `openai_service.py` | System-промпты для логистики, JSON-ответы, `response_format: json_object` |
| `parser_service.py` | Chrome WebDriver, stealth-скрипты, детекция блокировок, скриншот через CDP |
| `history_service.py` | Append-only история с лимитом записей |
| `api.py` | Оркестрация сервисов, HTTP-ошибки, `asyncio.gather` для parse_demo |

---

## Формат ответов AI

### Текстовый анализ (`TextAnalysisResponse`)

| Поле | Тип | Описание |
|------|-----|----------|
| `company_positioning` | string | Позиционирование компании |
| `target_audience` | string[] | Сегменты клиентов |
| `strengths` | string[] | Сильные стороны |
| `weaknesses` | string[] | Слабые стороны |
| `unique_offers` | string[] | Уникальные предложения |
| `service_portfolio` | string[] | Ключевые логистические услуги |
| `digital_maturity` | string | Оценка цифровой зрелости |
| `competitive_advantages` | string[] | Конкурентные преимущества |
| `market_risks` | string[] | Рыночные риски |
| `recommendations` | string[] | Рекомендации для своей стратегии |
| `innovation_score` | float 0–10 | Инновационность |
| `customer_focus_score` | float 0–10 | Клиентоориентированность |
| `logistics_maturity_score` | float 0–10 | Зрелость логистики |
| `technology_adoption_score` | float 0–10 | Внедрение технологий |
| `customer_service_score` | float 0–10 | Клиентский сервис |
| `scalability_assessment` | string | низкая / средняя / высокая |
| `summary` | string | Краткое резюме |

### Визуальный анализ (`ImageAnalysisResponse`)

| Поле | Тип | Описание |
|------|-----|----------|
| `description` | string | Описание изображения |
| `company_positioning` | string | Позиционирование через визуал |
| `visual_style_assessment` | string | Оценка стиля |
| `marketing_insights` | string[] | Маркетинговые инсайты |
| `trust_factors` | string[] | Элементы доверия |
| `conversion_elements` | string[] | CTA, формы, калькуляторы |
| `design_strengths` | string[] | Сильные стороны дизайна |
| `design_weaknesses` | string[] | Слабые стороны дизайна |
| `design_score` | float 0–10 | Качество дизайна |
| `usability_score` | float 0–10 | Удобство интерфейса |
| `brand_strength_score` | float 0–10 | Сила бренда |
| `animation_potential` | float 0–10 | Потенциал анимации |
| `competitor_positioning` | string | Как конкурент продаёт через визуал |
| `recommendations` | string[] | Рекомендации для улучшения |

---

## История запросов

- Файл: путь из `HISTORY_FILE` (по умолчанию `history.json` в корне проекта).
- При каждом успешном анализе добавляется запись с UUID, типом, timestamp и preview входа (до 200 символов).
- Для `parse` в историю **не** сохраняется `screenshot_base64` (только аналитика и parsed-метаданные).
- Новые записи добавляются в начало списка; лишние обрезаются по `HISTORY_MAX_ENTRIES`.

---

## Устранение неполадок

### `503 — OpenAI API key не настроен`

Укажите реальный ключ в `.env`, перезапустите сервер. Placeholder `sk-your-openai-api-key-here` не считается валидным.

### `502 — Ошибка Selenium/Chrome`

- Установите [Google Chrome](https://www.google.com/chrome/).
- Если Chrome не в PATH, задайте `CHROME_BINARY_PATH` (полный путь к исполняемому файлу).
- Обновите пакеты: `pip install -U selenium undetected-chromedriver`.

### `403 — Сайт заблокировал автоматический доступ`

- Установите `SELENIUM_HEADLESS=false`.
- Попробуйте `SELENIUM_USE_UNDETECTED=true`.
- Некоторые сайты (Cloudflare, CAPTCHA) не обходятся в демо-режиме — используйте ручной скриншот во вкладке «Изображение».

### `504 — Chrome не успел загрузить страницу`

Увеличьте `SELENIUM_TIMEOUT` (например, до `90`) и `SELENIUM_WAIT_AFTER_LOAD_MS`.

### `502 — Модель вернула невалидный JSON`

Редкий сбой парсинга ответа модели. Повторите запрос или смените модель в `.env`.

### Пустой или короткий текст со страницы

SPA-сайты могут требовать больше времени на рендер — увеличьте `SELENIUM_WAIT_AFTER_LOAD_MS`. Текст для AI обрезается до 20 000 символов.

---

## Технологии

| Слой | Стек |
|------|------|
| Backend | Python 3.11+, FastAPI, Uvicorn, Pydantic v2 |
| AI | OpenAI API (`AsyncOpenAI`), JSON mode |
| Парсинг | Selenium 4, undetected-chromedriver (опционально) |
| Frontend | Vanilla HTML, CSS, JavaScript (без сборки) |
| Хранение | JSON-файл (`history.json`) |

**Зависимости** (`requirements.txt`):

```
fastapi, uvicorn, python-multipart, openai, httpx,
beautifulsoup4, python-dotenv, pydantic, pydantic-settings,
selenium, undetected-chromedriver, setuptools
```

> `beautifulsoup4` и `httpx` указаны в зависимостях; основной парсинг страниц реализован через Selenium + Chrome.

---

## Ограничения MVP

- Нет аутентификации и multi-tenant — сервер рассчитан на локальное или внутреннее использование.
- CORS открыт для всех origin (`allow_origins=["*"]`).
- История хранится в локальном JSON, без базы данных.
- Парсинг URL — демо: не гарантирует обход всех антибот-систем.
- Стоимость запросов зависит от моделей OpenAI; `parse_demo` делает **два** вызова API (текст + vision).
- Скриншоты длинных страниц ограничены высотой окна (до 8000 px).

---

## Дополнительно

- Интерактивная документация: http://localhost:8000/docs
- Расширенное описание API (может частично устареть): [docs.md](docs.md)
