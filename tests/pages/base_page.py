from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/") -> None:
        self.page.goto(f"{self.base_url}{path}", wait_until="domcontentloaded")

    def is_internal_url(self, url: str) -> bool:
        if not url:
            return False
        lowered = url.lower()
        if lowered.startswith(("mailto:", "tel:", "javascript:")):
            return False
        if url.startswith(("http://", "https://")):
            return url.startswith(self.base_url)
        return True

    def absolute_url(self, url: str) -> str:
        if url.startswith("http://") or url.startswith("https://"):
            return url
        if url.startswith("/"):
            return f"{self.base_url}{url}"
        return f"{self.base_url}/{url}"
