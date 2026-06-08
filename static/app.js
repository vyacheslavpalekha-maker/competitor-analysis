const API = "";

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const resultsEl = $("#results");
const toastEl = $("#toast");

function showToast(message, type = "error") {
  toastEl.textContent = message;
  toastEl.className = `toast toast--${type}`;
  setTimeout(() => toastEl.classList.add("hidden"), 4000);
}

function setLoading(btn, loading) {
  btn.disabled = loading;
  btn.querySelector(".btn__text").classList.toggle("hidden", loading);
  btn.querySelector(".btn__loader").classList.toggle("hidden", !loading);
}

async function apiRequest(path, options = {}) {
  const res = await fetch(`${API}${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail;
    const message = Array.isArray(detail)
      ? detail.map((d) => d.msg).join("; ")
      : detail || `Ошибка ${res.status}`;
    throw new Error(message);
  }
  return data;
}

function renderList(title, items) {
  if (!items?.length) return "";
  return `
    <h3>${title}</h3>
    <ul>${items.map((i) => `<li>${escapeHtml(String(i))}</li>`).join("")}</ul>
  `;
}

function renderScores(scores) {
  const entries = Object.entries(scores).filter(([, v]) => v != null);
  if (!entries.length) return "";
  return `
    <h3>Оценки</h3>
    <div class="scores">
      ${entries
        .map(
          ([label, value]) => `
        <div class="score-item">
          <span class="score-item__label">${escapeHtml(label)}</span>
          <div class="score-item__bar"><div class="score-item__fill" style="width:${value * 10}%"></div></div>
          <span class="score-item__value">${escapeHtml(String(value))}/10</span>
        </div>`
        )
        .join("")}
    </div>
  `;
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function renderTextAnalysis(data) {
  return `
    <div class="result-card">
      <span class="tag">Анализ текста</span>
      <h2>Конкурентный анализ</h2>
      <h3>Резюме</h3>
      <p>${escapeHtml(data.summary)}</p>
      <h3>Позиционирование</h3>
      <p>${escapeHtml(data.company_positioning)}</p>
      ${renderList("Целевая аудитория", data.target_audience)}
      ${renderList("Сильные стороны", data.strengths)}
      ${renderList("Слабые стороны", data.weaknesses)}
      ${renderList("Уникальные предложения", data.unique_offers)}
      ${renderList("Портфель услуг", data.service_portfolio)}
      <h3>Цифровая зрелость</h3>
      <p>${escapeHtml(data.digital_maturity)}</p>
      ${renderList("Конкурентные преимущества", data.competitive_advantages)}
      ${renderList("Рыночные риски", data.market_risks)}
      ${renderList("Рекомендации", data.recommendations)}
      ${renderScores({
        "Инновации": data.innovation_score,
        "Клиентоориентированность": data.customer_focus_score,
        "Зрелость логистики": data.logistics_maturity_score,
        "Внедрение технологий": data.technology_adoption_score,
        "Клиентский сервис": data.customer_service_score,
      })}
      <h3>Масштабируемость</h3>
      <p>${escapeHtml(data.scalability_assessment)}</p>
    </div>
  `;
}

function renderImageAnalysis(data) {
  return `
    <div class="result-card">
      <span class="tag">Анализ изображения</span>
      <h2>Визуальный анализ конкурента</h2>
      <h3>Описание</h3>
      <p>${escapeHtml(data.description)}</p>
      <h3>Позиционирование компании</h3>
      <p>${escapeHtml(data.company_positioning)}</p>
      <h3>Оценка визуального стиля</h3>
      <p>${escapeHtml(data.visual_style_assessment)}</p>
      ${renderList("Маркетинговые инсайты", data.marketing_insights)}
      ${renderList("Факторы доверия", data.trust_factors)}
      ${renderList("Конверсионные элементы", data.conversion_elements)}
      ${renderList("Сильные стороны дизайна", data.design_strengths)}
      ${renderList("Слабые стороны дизайна", data.design_weaknesses)}
      ${renderScores({
        "Дизайн": data.design_score,
        "Юзабилити": data.usability_score,
        "Сила бренда": data.brand_strength_score,
        "Потенциал анимации": data.animation_potential,
      })}
      <h3>Позиционирование через визуал</h3>
      <p>${escapeHtml(data.competitor_positioning)}</p>
      ${renderList("Рекомендации", data.recommendations)}
    </div>
  `;
}

function renderParseDemo(data) {
  const p = data.parsed;
  const textAnalysis = data.text_analysis || data.analysis;
  const screenshot = data.screenshot_base64
    ? `<div class="screenshot-preview"><img src="data:image/png;base64,${data.screenshot_base64}" alt="Скриншот страницы"></div>`
    : "";
  return `
    <div class="result-card">
      <span class="tag">Парсинг URL (Selenium + Chrome)</span>
      <h2>Данные со страницы</h2>
      ${screenshot}
      <dl class="parsed-block">
        <dt>URL</dt><dd>${escapeHtml(p.url)}</dd>
        <dt>Title</dt><dd>${escapeHtml(p.title || "—")}</dd>
        <dt>H1</dt><dd>${escapeHtml(p.h1 || "—")}</dd>
        <dt>Meta description</dt><dd>${escapeHtml(p.meta_description || "—")}</dd>
        <dt>Объём текста</dt><dd>${escapeHtml(String(p.text_length || 0))} символов</dd>
      </dl>
      ${renderList("Заголовки", p.headings)}
      <h3>Фрагмент текста страницы</h3>
      <p class="page-text-preview">${escapeHtml(p.page_text_preview || p.first_paragraph || "—")}</p>
      <h2>Текстовый анализ</h2>
      ${renderTextAnalysis(textAnalysis)}
      ${data.visual_analysis ? `<h2>Визуальный анализ (скриншот)</h2>${renderImageAnalysis(data.visual_analysis)}` : ""}
    </div>
  `;
}

function showResults(html) {
  resultsEl.innerHTML = html;
  resultsEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

$$(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    $$(".tab").forEach((t) => t.classList.remove("tab--active"));
    $$(".panel").forEach((p) => p.classList.remove("panel--active"));
    tab.classList.add("tab--active");
    $(`#panel-${tab.dataset.tab}`).classList.add("panel--active");
    if (tab.dataset.tab === "history") loadHistory();
  });
});

$("#btn-analyze-text").addEventListener("click", async () => {
  const text = $("#text-input").value.trim();
  if (!text) return showToast("Введите текст для анализа");
  const btn = $("#btn-analyze-text");
  setLoading(btn, true);
  try {
    const data = await apiRequest("/analyze_text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    showResults(renderTextAnalysis(data));
  } catch (e) {
    showToast(e.message);
  } finally {
    setLoading(btn, false);
  }
});

const uploadZone = $("#upload-zone");
const imageInput = $("#image-input");
const imagePreview = $("#image-preview");
const analyzeImageBtn = $("#btn-analyze-image");

$("#browse-btn").addEventListener("click", (e) => {
  e.stopPropagation();
  imageInput.click();
});

uploadZone.addEventListener("click", () => imageInput.click());

uploadZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  uploadZone.classList.add("upload-zone--dragover");
});

uploadZone.addEventListener("dragleave", () => {
  uploadZone.classList.remove("upload-zone--dragover");
});

uploadZone.addEventListener("drop", (e) => {
  e.preventDefault();
  uploadZone.classList.remove("upload-zone--dragover");
  if (e.dataTransfer.files.length) handleImageFile(e.dataTransfer.files[0]);
});

imageInput.addEventListener("change", () => {
  if (imageInput.files.length) handleImageFile(imageInput.files[0]);
});

function handleImageFile(file) {
  if (!file.type.startsWith("image/")) return showToast("Выберите файл изображения");
  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.src = e.target.result;
    imagePreview.classList.remove("hidden");
    uploadZone.querySelector(".upload-zone__content").classList.add("hidden");
    analyzeImageBtn.disabled = false;
  };
  reader.readAsDataURL(file);
}

analyzeImageBtn.addEventListener("click", async () => {
  const file = imageInput.files[0];
  if (!file) return showToast("Выберите изображение");
  const btn = analyzeImageBtn;
  setLoading(btn, true);
  try {
    const form = new FormData();
    form.append("file", file);
    const data = await apiRequest("/analyze_image", { method: "POST", body: form });
    showResults(renderImageAnalysis(data));
  } catch (e) {
    showToast(e.message);
  } finally {
    setLoading(btn, false);
  }
});

$("#btn-parse-url").addEventListener("click", async () => {
  const url = $("#url-input").value.trim();
  if (!url) return showToast("Введите URL");
  const btn = $("#btn-parse-url");
  setLoading(btn, true);
  try {
    const data = await apiRequest("/parse_demo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    showResults(renderParseDemo(data));
  } catch (e) {
    showToast(e.message);
  } finally {
    setLoading(btn, false);
  }
});

async function loadHistory() {
  const listEl = $("#history-list");
  try {
    const data = await apiRequest("/history");
    if (!data.entries.length) {
      listEl.innerHTML = '<p class="empty-state">История пуста</p>';
      return;
    }
    listEl.innerHTML = data.entries
      .map(
        (e) => `
      <div class="history-item" data-id="${e.id}">
        <div class="history-item__meta">
          <span>${e.type === "text" ? "📝 Текст" : e.type === "image" ? "🖼️ Изображение" : "🔗 URL"}</span>
          <span>${new Date(e.timestamp).toLocaleString("ru-RU")}</span>
        </div>
        <div class="history-item__preview">${escapeHtml(e.input_preview)}</div>
      </div>
    `
      )
      .join("");

    $$(".history-item").forEach((item) => {
      item.addEventListener("click", () => {
        const entry = data.entries.find((e) => e.id === item.dataset.id);
        if (!entry) return;
        if (entry.type === "text" || entry.type === "parse") {
          if (entry.type === "parse") {
            showResults(renderParseDemo(entry.result));
          } else {
            showResults(renderTextAnalysis(entry.result));
          }
        } else {
          showResults(renderImageAnalysis(entry.result));
        }
      });
    });
  } catch (e) {
    listEl.innerHTML = `<p class="empty-state">Ошибка загрузки: ${escapeHtml(e.message)}</p>`;
  }
}

$("#btn-refresh-history").addEventListener("click", loadHistory);
