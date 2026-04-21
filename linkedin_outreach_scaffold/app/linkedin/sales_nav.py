from __future__ import annotations

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

from app.browser.overlays import annotate_page
from app.config import AppConfig
from app.models import OutreachRow


class SalesNavigatorError(RuntimeError):
    pass


def open_sales_nav_target(page: Page, row: OutreachRow, cfg: AppConfig) -> None:
    if row.sales_nav_profile_url:
        page.goto(str(row.sales_nav_profile_url), wait_until="domcontentloaded")
        return

    page.goto(cfg.sales_nav_home_url, wait_until="domcontentloaded")

    query = row.full_name if not row.company else f"{row.full_name} {row.company}"
    search_candidates = [
        page.get_by_role("textbox", name="Search"),
        page.locator("input[placeholder*='Search']").first,
        page.locator("input[type='search']").first,
    ]

    search_box: Locator | None = None
    for candidate in search_candidates:
        try:
            if candidate.count() > 0:
                candidate.wait_for(state="visible", timeout=5000)
                search_box = candidate
                break
        except PlaywrightTimeoutError:
            continue

    if search_box is None:
        raise SalesNavigatorError("Could not locate Sales Navigator search input")

    search_box.click()
    search_box.fill(query)
    search_box.press("Enter")

    result_link = page.get_by_role("link", name=row.full_name).first
    try:
        result_link.wait_for(state="visible", timeout=10000)
        result_link.click()
    except PlaywrightTimeoutError as exc:
        raise SalesNavigatorError(f"Could not resolve Sales Navigator lead for {row.full_name}") from exc


def _find_inmail_subject_input(page: Page) -> Locator:
    candidates = [
        page.locator("input[name*='subject']").first,
        page.locator("input[placeholder*='Subject']").first,
        page.locator("input[placeholder*='subject']").first,
        page.locator("input[type='text']").first,
        page.locator("input[aria-label*='Subject']").first,
        page.locator("input").first,
    ]
    for locator in candidates:
        try:
            if locator.count() > 0:
                locator.wait_for(state="visible", timeout=5000)
                return locator
        except PlaywrightTimeoutError:
            continue
    raise SalesNavigatorError("Could not locate InMail subject input")


def _find_inmail_body_box(page: Page) -> Locator:
    candidates = [
        # Modern LinkedIn selectors
        page.locator("div.msg-form__contenteditable").last,
        page.locator("div[data-test-id='message-overlay']").locator("div[contenteditable='true']").first,
        page.locator("div[role='textbox'][contenteditable='true']").first,
        page.locator("div.ql-editor").first,
        page.locator("div[aria-label*='Write a message']").first,
        page.locator("div[placeholder*='Write a message']").first,
        # Fallback selectors
        page.locator("div[role='textbox']").last,
        page.locator("div[contenteditable='true']").last,
    ]
    for locator in candidates:
        try:
            if locator.count() > 0:
                locator.wait_for(state="visible", timeout=5000)
                return locator
        except PlaywrightTimeoutError:
            continue
    raise SalesNavigatorError("Could not locate InMail body editor")


def prepare_sales_nav_inmail_draft(page: Page, row: OutreachRow, cfg: AppConfig) -> None:
    if not row.message_subject:
        raise SalesNavigatorError("message_subject is required for Sales Navigator InMail")
    if len(row.message_subject) > cfg.inmail_subject_max:
        raise SalesNavigatorError("message_subject exceeds configured InMail subject limit")
    if len(row.message_body) > cfg.inmail_body_max:
        raise SalesNavigatorError("message_body exceeds configured InMail body limit")

    message_buttons = [
        page.get_by_role("button", name="Message").first,
        page.get_by_role("button", name="InMail").first,
    ]

    clicked = False
    for button in message_buttons:
        try:
            if button.count() > 0:
                button.click()
                clicked = True
                break
        except Exception:
            continue

    if not clicked:
        raise SalesNavigatorError("Could not open Sales Navigator message composer")

    # Wait for the InMail composer modal to fully load
    page.wait_for_timeout(3000)

    subject_box = _find_inmail_subject_input(page)
    body_box = _find_inmail_body_box(page)

    subject_box.click()
    subject_box.fill(row.message_subject)

    body_box.click()
    body_box.fill(row.message_body)
    if not body_box.inner_text().strip():
        page.keyboard.press("Control+a")
        page.keyboard.type(row.message_body)

    annotate_page(page, "InMail draft prepared. Please review and click Send manually.")


__all__ = [
    "SalesNavigatorError",
    "open_sales_nav_target",
    "prepare_sales_nav_inmail_draft",
]
