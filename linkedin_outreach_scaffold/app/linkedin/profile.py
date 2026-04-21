from __future__ import annotations

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from app.linkedin.detectors import detect_connection_state
from app.linkedin.locators import PROFILE_TOP_CARD_SELECTOR


class ProfileNavigationError(RuntimeError):
    pass


def open_profile(page: Page, profile_url: str) -> None:
    page.goto(profile_url, wait_until="domcontentloaded")
    try:
        page.locator(PROFILE_TOP_CARD_SELECTOR).first.wait_for(state="visible", timeout=10000)
    except PlaywrightTimeoutError as exc:
        raise ProfileNavigationError(f"Profile did not load correctly: {profile_url}") from exc


def resolve_connection_state(page: Page, profile_url: str) -> str:
    open_profile(page, profile_url)
    return detect_connection_state(page)


__all__ = ["ProfileNavigationError", "open_profile", "resolve_connection_state"]
