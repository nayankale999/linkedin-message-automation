from __future__ import annotations

import sys

from app.audit.events import log_event
from app.browser.session import launch_browser, wait_for_manual_login
from app.config import AppConfig
from app.logger import configure_logging
from app.orchestration.runner import handle_row_failure, process_row
from app.runtime import make_run_id
from app.sheets.client import SheetsClient


def main() -> int:
    cfg = AppConfig()
    cfg.prepare_directories()
    configure_logging(cfg.logs_dir)

    log_event("application_starting")
    sheets = SheetsClient(cfg)
    rows = sheets.fetch_pending_rows(limit=cfg.max_rows_per_run)

    if not rows:
        print("No pending rows found.")
        log_event("no_pending_rows")
        return 0

    print(f"\n🚀 Starting outreach campaign with {len(rows)} contacts")
    print("Each contact will be processed ONE AT A TIME with manual review.")
    print("You can stop at any time by choosing 'n' when asked to continue.\n")

    browser = launch_browser(cfg)
    run_id = make_run_id()

    try:
        wait_for_manual_login(browser.page, cfg)

        for i, row in enumerate(rows):
            try:
                sheets.mark_row_processing(row, run_id)
                process_row(row, browser.page, sheets, cfg, run_id)

                # If there are more rows, ask user if they want to continue
                if i < len(rows) - 1:
                    print(f"\nProcessed {row.full_name}. {len(rows) - i - 1} more contacts remaining.")
                    continue_choice = input("Continue to next contact? (y/n): ").strip().lower()
                    if continue_choice != 'y':
                        print("Stopping processing as requested.")
                        break

            except Exception as exc:
                handle_row_failure(row, browser.page, sheets, cfg, run_id, exc)
                # Ask if user wants to continue after a failure
                if i < len(rows) - 1:
                    continue_choice = input("Continue to next contact after error? (y/n): ").strip().lower()
                    if continue_choice != 'y':
                        print("Stopping processing as requested.")
                        break
    finally:
        browser.close()
        log_event("application_finished")
        print("\n🏁 Outreach campaign completed!")
        print("Check your Google Sheet for updated results.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
