from __future__ import annotations

from typing import Iterable

from playwright.sync_api import Locator, Page

from tests.pages.base_page import BasePage


class HomePage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page=page, base_url=base_url)

    def open_home(self) -> None:
        self.open("/")

    def menu_links(self) -> Locator:
        return self.page.locator("header nav a[href]")

    def cta_candidates(self) -> Locator:
        # Ключевые CTA-кнопки и ссылки по текстам (регистронезависимо)
        return self.page.locator(
            "a:has-text('Оставить заявку'), "
            "button:has-text('Оставить заявку'), "
            "a:has-text('Отправить заявку'), "
            "button:has-text('Отправить заявку'), "
            "a:has-text('Связаться'), "
            "button:has-text('Связаться'), "
            "a:has-text('Заказать'), "
            "button:has-text('Заказать')"
        )

    def logo_candidates(self) -> Locator:
        return self.page.locator(
            "header a[href='/'], header a[href='index.html'], "
            "header a.navbar-brand[href], header .logo a[href], a.logo[href], .logo a[href]"
        )

    def all_links(self) -> Locator:
        return self.page.locator("a[href]")

    def auth_links(self) -> Locator:
        return self.page.locator(
            "a:has-text('Войти'), a:has-text('Личный кабинет'), "
            "a:has-text('Login'), a:has-text('Sign in')"
        )

    def search_input(self) -> Locator:
        return self.page.locator(
            "input[type='search'], input[name*='search' i], "
            "input[placeholder*='поиск' i], input[placeholder*='search' i]"
        ).first

    def search_submit(self) -> Locator:
        return self.page.locator(
            "button[type='submit']:has-text('Поиск'), button[type='submit']:has-text('Search'), "
            "button[aria-label*='search' i], button[aria-label*='поиск' i]"
        ).first

    def contact_forms(self) -> Locator:
        return self.page.locator("form")

    def form_submit_button(self, form: Locator) -> Locator:
        return form.locator("button[type='submit'], input[type='submit']").first

    def form_email_input(self, form: Locator) -> Locator:
        return form.locator("input[type='email']").first

    def form_required_inputs(self, form: Locator) -> Locator:
        return form.locator("input[required], textarea[required], select[required]")

    def likely_feedback_form(self) -> Locator:
        # Берем форму с textarea или email как наиболее вероятную форму обратной связи.
        forms = self.contact_forms()
        for index in range(forms.count()):
            form = forms.nth(index)
            has_textarea = form.locator("textarea").count() > 0
            has_email = form.locator("input[type='email']").count() > 0
            if has_textarea or has_email:
                return form
        return forms.first

    @staticmethod
    def sanitize_links(raw_links: Iterable[str | None]) -> list[str]:
        links: list[str] = []
        for link in raw_links:
            if not link:
                continue
            href = link.strip()
            if (
                not href
                or href.startswith("#")
                or href.startswith("javascript:")
                or href.startswith("mailto:")
                or href.startswith("tel:")
            ):
                continue
            links.append(href)
        return links
