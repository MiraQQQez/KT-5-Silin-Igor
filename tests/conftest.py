import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright


BASE_URL = "https://lyambdapro.com"


@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Browser:
    browser = playwright_instance.chromium.launch(headless=True)
    yield browser
    browser.close()


@pytest.fixture()
def context(browser: Browser) -> BrowserContext:
    context = browser.new_context(ignore_https_errors=True)
    yield context
    context.close()


@pytest.fixture()
def page(context: BrowserContext) -> Page:
    page = context.new_page()
    page.set_default_timeout(15000)
    return page


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL
