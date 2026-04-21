from __future__ import annotations

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from app.linkedin.locators import CONNECTION_TEXT_MARKERS, NON_CONNECTION_TEXT_MARKERS


class ConnectionDetectionError(RuntimeError):
    pass


def detect_connection_state(page: Page) -> str:
    # If a Message button is directly visible on the profile page, always use it —
    # regardless of connection degree (1st, 2nd, 3rd, or InMail-enabled non-connection).
    message_button = page.get_by_role("button", name="Message")
    if message_button.count() > 0 and message_button.first.is_visible():
        return "1st_degree"

    try:
        body_text = page.locator("body").inner_text(timeout=5000)
    except PlaywrightTimeoutError as exc:
        raise ConnectionDetectionError("Timed out while reading profile page text") from exc

    lowered = body_text.lower()

    # Check for explicit connection indicators
    if any(marker.lower() in lowered for marker in CONNECTION_TEXT_MARKERS):
        return "1st_degree"

    # Connect/Follow buttons mean we're not connected
    connect_button = page.get_by_role("button", name="Connect")
    follow_button = page.get_by_role("button", name="Follow")
    if connect_button.count() > 0 or follow_button.count() > 0:
        return "not_connected"

    # More button typically means InMail is available (non-connection)
    more_button = page.get_by_role("button", name="More")
    if more_button.count() > 0:
        return "not_connected"

    if "send an inmail" in lowered or "inmail" in lowered:
        return "not_connected"

    return "unknown"


__all__ = ["ConnectionDetectionError", "detect_connection_state"]
