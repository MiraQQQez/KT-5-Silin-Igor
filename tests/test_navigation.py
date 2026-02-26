from __future__ import annotations

from urllib.parse import urlparse

import pytest
from playwright.sync_api import expect

from tests.pages.home_page import HomePage


@pytest.mark.navigation
def test_nav_01_main_menu_navigation(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    menu = home_page.menu_links()
    menu_count = menu.count()
    assert menu_count > 0, "В шапке не найдены пункты меню"

    checked = 0
    for i in range(menu_count):
        href = menu.nth(i).get_attribute("href")
        if not href:
            continue
        if href.startswith("#"):
            continue
        if not home_page.is_internal_url(href):
            continue

        target = home_page.absolute_url(href)
        response = page.request.get(target, fail_on_status_code=False)
        assert response.status < 400, f"Пункт меню ведет на ошибку: {target} ({response.status})"
        checked += 1

    assert checked > 0, "Не удалось проверить ни одного внутреннего пункта меню"


@pytest.mark.navigation
def test_nav_02_cta_buttons(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    ctas = home_page.cta_candidates()
    cta_count = ctas.count()
    assert cta_count > 0, "Не найдены CTA-кнопки по ожидаемым текстам"

    first_cta = ctas.first
    expect(first_cta).to_be_visible()

    href = first_cta.get_attribute("href")
    if href:
        target = home_page.absolute_url(href)
        response = page.request.get(target, fail_on_status_code=False)
        assert response.status < 400, f"CTA ведет на ошибку: {target} ({response.status})"
    else:
        first_cta.click()
        assert "#" in page.url or page.url.startswith(base_url), "Клик по CTA не привел к целевому состоянию"


@pytest.mark.navigation
def test_nav_03_logo_to_home(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    menu = home_page.menu_links()
    assert menu.count() > 0, "Нет пунктов меню для перехода на внутреннюю страницу"

    internal_href = None
    for i in range(menu.count()):
        candidate = menu.nth(i).get_attribute("href")
        if (
            candidate
            and not candidate.startswith("#")
            and home_page.is_internal_url(candidate)
            and candidate not in ("/", base_url)
        ):
            internal_href = candidate
            break

    assert internal_href, "Не найдена внутренняя страница для проверки логотипа"

    page.goto(home_page.absolute_url(internal_href), wait_until="domcontentloaded")

    logo = home_page.logo_candidates().first
    expect(logo).to_be_visible()
    logo.click()

    parsed = urlparse(page.url)
    assert parsed.netloc in (urlparse(base_url).netloc, ""), "Логотип уводит на другой домен"
    assert parsed.path in ("", "/", "/index.html"), (
        f"После клика по логотипу ожидалась главная, получено: {page.url}"
    )


@pytest.mark.navigation
def test_nav_04_browser_back_forward(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    menu = home_page.menu_links()
    assert menu.count() > 0, "Нет пунктов меню для проверки back/forward"

    target_url = None
    for i in range(menu.count()):
        href = menu.nth(i).get_attribute("href")
        if (
            href
            and not href.startswith("#")
            and home_page.is_internal_url(href)
            and href not in ("/", base_url)
        ):
            target_url = home_page.absolute_url(href)
            break

    assert target_url, "Не найдена внутренняя ссылка для проверки back/forward"

    start_url = page.url
    page.goto(target_url, wait_until="domcontentloaded")
    visited_url = page.url
    assert visited_url != start_url, "Переход на внутреннюю страницу не выполнен"

    page.go_back(wait_until="domcontentloaded")
    assert page.url.startswith(base_url), "После back ожидалась страница сайта"

    page.go_forward(wait_until="domcontentloaded")
    assert page.url == visited_url, "После forward ожидался возврат на внутреннюю страницу"


@pytest.mark.navigation
def test_nav_05_no_broken_links(page, base_url: str) -> None:
    home_page = HomePage(page=page, base_url=base_url)
    home_page.open_home()

    raw_links = home_page.all_links().evaluate_all("els => els.map(el => el.getAttribute('href'))")
    links = home_page.sanitize_links(raw_links)

    assert links, "На странице не найдено ссылок для проверки"

    broken: list[tuple[str, int]] = []
    checked = 0

    for link in links:
        absolute = home_page.absolute_url(link)
        response = page.request.get(absolute, fail_on_status_code=False, timeout=10000)
        checked += 1
        if response.status >= 400:
            broken.append((absolute, response.status))

    assert checked > 0, "Не удалось проверить ссылки"
    assert not broken, f"Найдены битые ссылки: {broken}"
