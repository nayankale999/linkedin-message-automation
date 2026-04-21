from __future__ import annotations

from playwright.sync_api import BrowserContext, Page, Playwright, sync_playwright

from app.config import AppConfig


class BrowserSession:
    def __init__(self, playwright: Playwright, context: BrowserContext, page: Page):
        self.playwright = playwright
        self.context = context
        self.page = page

    def close(self) -> None:
        self.context.close()
        self.playwright.stop()


def launch_browser(cfg: AppConfig) -> BrowserSession:
    playwright = sync_playwright().start()
    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(cfg.user_data_dir),
        channel=cfg.browser_channel,
        headless=cfg.headless,
        viewport={"width": 1440, "height": 960},
    )
    context.set_default_timeout(cfg.action_timeout_ms)
    context.set_default_navigation_timeout(cfg.navigation_timeout_ms)
    page = context.pages[0] if context.pages else context.new_page()
    return BrowserSession(playwright=playwright, context=context, page=page)


def wait_for_manual_login(page: Page, cfg: AppConfig) -> None:
    page.goto(cfg.linkedin_home_url)
    print("Please log into LinkedIn manually in the browser window.")
    input("After login is complete, press Enter here to continue... ")

    # Conservative validation: make sure the browser is still on a LinkedIn page.
    if "linkedin.com" not in page.url:
        raise RuntimeError("LinkedIn session validation failed. Browser is not on a LinkedIn page.")


__all__ = ["BrowserSession", "launch_browser", "wait_for_manual_login"]
