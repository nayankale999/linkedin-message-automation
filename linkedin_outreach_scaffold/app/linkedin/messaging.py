from __future__ import annotations

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

from app.browser.overlays import annotate_page


class DraftPreparationError(RuntimeError):
    pass


def _fill_composer(page: Page, body: str) -> None:
    """Wait for a contenteditable message box to appear, then fill it."""
    candidates = [
        page.locator("div.msg-form__contenteditable"),
        page.locator("div.msg-overlay-conversation-bubble div[contenteditable='true']"),
        page.locator("div[role='dialog'] div[contenteditable='true']"),
        page.locator("div[contenteditable='true'][role='textbox']"),
        page.locator("div.ql-editor"),
        page.locator("div[contenteditable='true']"),
    ]

    composer: Locator | None = None
    for candidate in candidates:
        try:
            candidate.last.wait_for(state="visible", timeout=5000)
            composer = candidate.last
            break
        except PlaywrightTimeoutError:
            continue

    if composer is None:
        raise DraftPreparationError("Could not find the message composer box")

    composer.click()
    composer.fill(body)

    # LinkedIn's Quill editor sometimes silently drops fill() — fall back to keystrokes
    if not composer.inner_text().strip():
        page.keyboard.press("Control+a")
        page.keyboard.type(body)


def prepare_message_draft(page: Page, body: str) -> str:
    """
    Open the message composer on a LinkedIn profile page and fill in the body.

    Tries the direct "Message" button first.  If that button is not present,
    clicks "More" and then "Message" from the dropdown (InMail path).

    Returns 'direct' or 'inmail' to indicate which path was taken.
    """
    message_btn = page.get_by_role("button", name="Message")

    if message_btn.count() > 0 and message_btn.first.is_visible():
        # --- Direct message path ---
        message_btn.first.click()
        _fill_composer(page, body)
        annotate_page(page, "Message draft ready. Review and click Send.")
        return "direct"

    # --- More → Message (InMail) path ---
    more_btn = page.get_by_role("button", name="More")
    if more_btn.count() == 0 or not more_btn.first.is_visible():
        raise DraftPreparationError(
            "Neither a 'Message' button nor a 'More' button was found on this profile page."
        )

    more_btn.first.click()

    # Wait for the dropdown to open, then click the Message item
    page.wait_for_timeout(1000)

    menu_candidates = [
        page.get_by_role("menuitem", name="Message"),
        page.locator("li").filter(has_text="Message"),
        page.locator("a").filter(has_text="Message"),
        page.locator("span").filter(has_text="Message"),
        page.locator("div").filter(has_text="Message"),
    ]

    clicked = False
    for item in menu_candidates:
        try:
            if item.first.count() > 0 and item.first.is_visible():
                item.first.click()
                clicked = True
                break
        except Exception:
            continue

    if not clicked:
        raise DraftPreparationError(
            "Clicked 'More' but could not find a 'Message' option in the dropdown."
        )

    # Wait for the InMail composer to load
    page.wait_for_timeout(2000)
    _fill_composer(page, body)
    annotate_page(page, "InMail draft ready. Review and click Send.")
    return "inmail"


__all__ = ["DraftPreparationError", "prepare_message_draft"]
