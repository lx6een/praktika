from contextlib import contextmanager

from playwright.sync_api import sync_playwright

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

# гуглил как убрать webdriver=true
_stealth_js = """
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
window.chrome = { runtime: {} };
"""


def launch_browser(pw):
    opts = {"headless": True, "args": ["--disable-blink-features=AutomationControlled"]}
    for ch in ("chrome", "msedge", None):
        try:
            if ch:
                return pw.chromium.launch(channel=ch, **opts)
            return pw.chromium.launch(**opts)
        except Exception:
            pass
    return pw.chromium.launch(headless=True)


def new_page_context(browser):
    ctx = browser.new_context(
        locale="ru-RU",
        timezone_id="Europe/Moscow",
        viewport={"width": 1920, "height": 1080},
        user_agent=UA,
    )
    ctx.add_init_script(_stealth_js)
    return ctx


@contextmanager
def open_page(timeout=20000):
    """Браузер + контекст + страница, в конце всё закрываем."""
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        ctx = new_page_context(browser)
        page = ctx.new_page()
        page.set_default_timeout(timeout)
        try:
            yield page
        finally:
            ctx.close()
            browser.close()
