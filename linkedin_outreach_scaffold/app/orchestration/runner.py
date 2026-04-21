from __future__ import annotations

from datetime import datetime

from playwright.sync_api import Page

from app.audit.events import log_event
from app.audit.screenshots import save_failure_screenshot
from app.browser.utils import print_user_gate
from app.config import AppConfig
from app.linkedin.profile import open_profile
from app.linkedin.messaging import DraftPreparationError, prepare_message_draft
from app.models import OutreachRow
from app.orchestration.state_machine import sent_result, terminal_result, waiting_result
from app.sheets.client import SheetsClient


class UserOutcomeError(RuntimeError):
    pass


def wait_for_user_send_confirmation() -> str:
    print("\n" + "="*50)
    print("MESSAGE DRAFT PREPARED")
    print("="*50)
    print("Please review the message in your browser and click 'Send' manually.")
    print("Options:")
    print("  s = I clicked Send successfully")
    print("  x = Skip this contact")
    print("  f = Failed to send (will retry later)")
    print("="*50)

    while True:
        choice = input("Your choice (s/x/f): ").strip().lower()
        if choice in {"s", "x", "f"}:
            return choice
        print("Please enter s, x, or f.")


def _utc_now() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def process_row(row: OutreachRow, page: Page, sheets: SheetsClient, cfg: AppConfig, run_id: str) -> None:
    print(f"\n{'='*60}")
    print(f"PROCESSING: {row.full_name}")
    print(f"Profile:    {row.linkedin_profile_url}")
    print(f"{'='*60}")

    log_event("row_processing_started", row_id=row.row_id, row_number=row.row_number)

    open_profile(page, str(row.linkedin_profile_url))
    message_mode = prepare_message_draft(page, row.message_body)

    print(f"Message path: {message_mode}")

    sheets.update_row_result(
        row,
        waiting_result(
            detail=f"Draft prepared via {message_mode}; waiting for user to send manually",
            connection_state=None,
            message_mode_used=message_mode,
            run_id=run_id,
        ),
    )

    user_outcome = wait_for_user_send_confirmation()

    if user_outcome == "s":
        sheets.update_row_result(
            row,
            sent_result(
                detail="User confirmed manual send",
                connection_state=None,
                message_mode_used=message_mode,
                run_id=run_id,
                sent_at=_utc_now(),
            ),
        )
        log_event("row_sent", row_id=row.row_id, row_number=row.row_number, message_mode=message_mode)
        print(f"Sent to {row.full_name}")
        return

    if user_outcome == "x":
        sheets.update_row_result(
            row,
            terminal_result(
                status="skipped",
                detail="User skipped after draft preparation",
                run_id=run_id,
                connection_state=None,
                message_mode_used=message_mode,
            ),
        )
        log_event("row_skipped", row_id=row.row_id, row_number=row.row_number, message_mode=message_mode)
        print(f"Skipped {row.full_name}")
        return

    if user_outcome == "f":
        raise UserOutcomeError("User reported send failure after draft preparation")


def handle_row_failure(row: OutreachRow, page: Page, sheets: SheetsClient, cfg: AppConfig, run_id: str, exc: Exception) -> None:
    screenshot = save_failure_screenshot(page, cfg, row)
    detail = f"{type(exc).__name__}: {exc} | screenshot={screenshot}"
    sheets.update_row_result(
        row,
        terminal_result(
            status="failed",
            detail=detail,
            run_id=run_id,
        ),
    )
    log_event(
        "row_failed",
        row_id=row.row_id,
        row_number=row.row_number,
        error_type=type(exc).__name__,
        error=str(exc),
        screenshot=str(screenshot),
    )


__all__ = ["handle_row_failure", "process_row", "wait_for_user_send_confirmation"]
