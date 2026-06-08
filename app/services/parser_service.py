import asyncio
import base64
import re
import threading
from dataclasses import dataclass

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from app.config import get_settings
from app.models.schemas import ParsedPageData

MAX_PAGE_TEXT_FOR_AI = 20_000
MAX_PAGE_TEXT_PREVIEW = 2_000

BLOCK_PATTERNS = (
    r"доступ к ресурсу ограничен",
    r"access denied",
    r"access to this resource",
    r"automated actions",
    r"automated request",
    r"please verify you are a human",
    r"just a moment",
    r"checking your browser",
    r"captcha",
    r"robot",
    r"bot detection",
    r"cf-browser-verification",
    r"подтвердите, что вы не робот",
)


class PageBlockedError(Exception):
    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


@dataclass
class BrowserPageResult:
    parsed: ParsedPageData
    page_text: str
    screenshot_base64: str


class ParserService:
    _driver_lock = threading.Lock()

    def _build_chrome_options(self) -> Options:
        cfg = get_settings()
        options = Options()
        if cfg.selenium_headless:
            options.add_argument("--headless=new")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-infobars")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--lang=ru-RU,ru")
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        if cfg.chrome_binary_path:
            options.binary_location = cfg.chrome_binary_path
        options.page_load_strategy = "eager"
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2,
        }
        options.add_experimental_option("prefs", prefs)
        return options

    def _navigate(self, driver: webdriver.Chrome, url: str, timeout: int) -> None:
        driver.set_page_load_timeout(timeout)
        driver.set_script_timeout(timeout)
        try:
            driver.get(url)
        except TimeoutException:
            driver.execute_script("window.stop();")

        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

    def _apply_stealth(self, driver: webdriver.Chrome) -> None:
        driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.chrome = { runtime: {} };
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['ru-RU', 'ru', 'en-US', 'en']
                    });
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5]
                    });
                """
            },
        )

    def _create_standard_driver(self) -> webdriver.Chrome:
        options = self._build_chrome_options()
        driver = webdriver.Chrome(options=options)
        self._apply_stealth(driver)
        return driver

    def _create_undetected_driver(self) -> webdriver.Chrome:
        import undetected_chromedriver as uc

        cfg = get_settings()
        options = uc.ChromeOptions()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--lang=ru-RU,ru")
        if cfg.chrome_binary_path:
            options.binary_location = cfg.chrome_binary_path

        driver = uc.Chrome(
            options=options,
            headless=cfg.selenium_headless,
            use_subprocess=False,
        )
        self._apply_stealth(driver)
        return driver

    def _create_driver(self) -> webdriver.Chrome:
        cfg = get_settings()
        with self._driver_lock:
            if cfg.selenium_use_undetected:
                try:
                    return self._create_undetected_driver()
                except Exception:
                    return self._create_standard_driver()
            return self._create_standard_driver()

    def _safe_quit(self, driver: webdriver.Chrome | None) -> None:
        if driver is None:
            return
        try:
            driver.quit()
        except Exception:
            pass

    def _detect_block(self, title: str | None, page_text: str, url: str) -> str | None:
        haystack = f"{title or ''}\n{page_text}\n{url}".lower()
        for pattern in BLOCK_PATTERNS:
            if re.search(pattern, haystack, re.IGNORECASE):
                return pattern
        if len(page_text.strip()) < 120 and re.search(
            r"ограничен|restricted|blocked|verify", haystack, re.IGNORECASE
        ):
            return "short_blocked_page"
        return None

    def _normalize_text(self, text: str) -> str:
        lines = [line.strip() for line in text.splitlines()]
        cleaned = [line for line in lines if line]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned))

    def _extract_headings(self, driver: webdriver.Chrome) -> list[str]:
        headings: list[str] = []
        for tag in ("h1", "h2", "h3"):
            for element in driver.find_elements(By.TAG_NAME, tag):
                text = element.text.strip()
                if text and text not in headings:
                    headings.append(text)
        return headings[:15]

    def _extract_meta_description(self, driver: webdriver.Chrome) -> str | None:
        for selector in ('meta[name="description"]', 'meta[property="og:description"]'):
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                content = elements[0].get_attribute("content")
                if content and content.strip():
                    return content.strip()
        return None

    def _capture_full_page_screenshot(self, driver: webdriver.Chrome) -> bytes:
        metrics = driver.execute_cdp_cmd("Page.getLayoutMetrics", {})
        content_width = int(metrics["contentSize"]["width"])
        content_height = int(metrics["contentSize"]["height"])
        driver.set_window_size(max(content_width, 1280), min(content_height, 8000))
        return driver.get_screenshot_as_png()

    def _fetch_page_sync(self, url: str) -> BrowserPageResult:
        cfg = get_settings()
        driver: webdriver.Chrome | None = None
        try:
            driver = self._create_driver()
            self._navigate(driver, url, cfg.selenium_timeout)
            driver.execute_script(
                "return new Promise(resolve => setTimeout(resolve, arguments[0]));",
                cfg.selenium_wait_after_load_ms,
            )

            title = driver.title.strip() or None
            headings = self._extract_headings(driver)
            h1 = headings[0] if headings else None
            meta_description = self._extract_meta_description(driver)
            page_text = self._normalize_text(driver.find_element(By.TAG_NAME, "body").text)

            block_reason = self._detect_block(title, page_text, url)
            if block_reason:
                raise PageBlockedError(
                    "Сайт заблокировал автоматический доступ (антибот). "
                    "Установите SELENIUM_HEADLESS=false в .env. "
                    "Для сложных сайтов попробуйте SELENIUM_USE_UNDETECTED=true."
                )

            screenshot_bytes = self._capture_full_page_screenshot(driver)

            parsed = ParsedPageData(
                url=url,
                title=title,
                h1=h1,
                meta_description=meta_description,
                headings=headings,
                page_text_preview=page_text[:MAX_PAGE_TEXT_PREVIEW],
                text_length=len(page_text),
                screenshot_captured=True,
            )
            return BrowserPageResult(
                parsed=parsed,
                page_text=page_text,
                screenshot_base64=base64.b64encode(screenshot_bytes).decode("utf-8"),
            )
        finally:
            self._safe_quit(driver)

    async def fetch_page(self, url: str) -> BrowserPageResult:
        return await asyncio.to_thread(self._fetch_page_sync, url)

    def build_analysis_text(self, parsed: ParsedPageData, page_text: str) -> str:
        parts = [
            f"URL: {parsed.url}",
            f"Title: {parsed.title or '—'}",
            f"H1: {parsed.h1 or '—'}",
            f"Meta description: {parsed.meta_description or '—'}",
        ]
        if parsed.headings:
            parts.append("Заголовки страницы:")
            parts.extend(f"- {heading}" for heading in parsed.headings)
        truncated = page_text[:MAX_PAGE_TEXT_FOR_AI]
        if len(page_text) > MAX_PAGE_TEXT_FOR_AI:
            truncated += "\n\n[Текст обрезан для анализа]"
        parts.append("\nПолный текст страницы:\n" + truncated)
        return "\n".join(parts)


parser_service = ParserService()
