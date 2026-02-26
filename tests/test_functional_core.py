from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.pages.home_page import HomePage


@pytest.mark.auth
def test_auth_01_auth_link_available(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    auth_links = home_page.auth_links()
    if auth_links.count() == 0:
        pytest.skip("На сайте не обнаружены элементы авторизации (вход/личный кабинет)")

    auth_link = auth_links.first
    expect(auth_link).to_be_visible()

    href = auth_link.get_attribute("href")
    assert href, "Ссылка авторизации найдена, но href пустой"

    target = home_page.absolute_url(href)
    response = page.request.get(target, fail_on_status_code=False)
    assert response.status < 400, f"Ссылка авторизации ведет на ошибку: {target} ({response.status})"


@pytest.mark.search
def test_search_01_search_field_submission(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    search_input = home_page.search_input()
    if search_input.count() == 0:
        pytest.skip("На сайте не обнаружено поле поиска")

    expect(search_input).to_be_visible()
    search_input.fill("разработка")
    search_input.press("Enter")
    page.wait_for_load_state("domcontentloaded")

    # Проверяем, что после поиска страница остается рабочей и не уходит в 4xx/5xx.
    response = page.request.get(page.url, fail_on_status_code=False)
    assert response.status < 400, f"После выполнения поиска страница вернула ошибку: {page.url} ({response.status})"


@pytest.mark.forms
def test_form_01_required_fields_validation(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    forms = home_page.contact_forms()
    if forms.count() == 0:
        pytest.skip("На сайте не обнаружены формы")

    form = home_page.likely_feedback_form()
    submit_button = home_page.form_submit_button(form)
    if submit_button.count() == 0:
        pytest.skip("Найдена форма, но кнопка отправки не обнаружена")

    required_inputs = home_page.form_required_inputs(form)
    if required_inputs.count() == 0:
        pytest.skip("У формы не найдены обязательные поля для проверки валидации")

    submit_button.click()
    invalid_count = form.locator(":invalid").count()
    assert invalid_count > 0, "После пустой отправки не сработала HTML-валидация обязательных полей"


@pytest.mark.forms
def test_form_02_invalid_email_validation(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    forms = home_page.contact_forms()
    if forms.count() == 0:
        pytest.skip("На сайте не обнаружены формы")

    form = home_page.likely_feedback_form()
    email_input = home_page.form_email_input(form)
    if email_input.count() == 0:
        pytest.skip("В форме не найдено поле email")

    email_input.fill("invalid-email")
    email_input.blur()

    is_valid = email_input.evaluate("el => el.checkValidity()")
    assert is_valid is False, "Невалидный email был принят как валидный"
