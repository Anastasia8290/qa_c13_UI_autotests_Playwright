import pytest
from pathlib import Path
from playwright.sync_api import sync_playwright

# --- Блок 1: Настройка маркеров (из твоей старой версии) ---
def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: mark test as smoke")

# --- Блок 2: Базовые фикстуры Playwright (САМОЕ ВАЖНОЕ) ---
# Без этих трёх функций тесты не смогут получить объект page

@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        # headless=False нужен, чтобы видеть браузер при локальной отладке.
        # Для CI/CD обычно ставят True.
        browser = p.chromium.launch(headless=False)
        yield browser
        browser.close()

@pytest.fixture(scope="session")
def context(browser):
    context = browser.new_context()
    yield context
    context.close()

@pytest.fixture
def page(context):
    page = context.new_page()
    yield page
    page.close()

# --- Блок 3: Хук для скриншотов (твой текущий код) ---
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        page = item.funcargs.get("page")
        if page:
            Path("screenshots").mkdir(exist_ok=True)
            screenshot_path = f"screenshots/{item.name}.png"
            page.screenshot(path=screenshot_path)
