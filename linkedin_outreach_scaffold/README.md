# LinkedIn Outreach Assistant (Human-Supervised Draft Prep)

This project is a Python + Playwright scaffold for a **human-supervised** outreach workflow:

- opens a visible browser
- waits for you to log into LinkedIn manually
- reads pending rows from Google Sheets
- opens the target profile URL from the sheet
- prepares either a LinkedIn message draft or a Sales Navigator InMail draft
- **never clicks Send**
- waits for you to manually click Send in the browser and then confirm the outcome in the terminal

## Important operating constraints

This scaffold is intentionally designed around visible, operator-driven usage:

- manual LinkedIn login only
- no credential handling in code
- no headless sending
- no automated Send click
- one row at a time

You should review LinkedIn's current rules and use this only in ways that are compliant with your account, contract, and internal policies.

## Project structure

```text
linkedin_outreach_scaffold/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── models.py
│   ├── logger.py
│   ├── runtime.py
│   ├── sheets/
│   ├── browser/
│   ├── linkedin/
│   ├── orchestration/
│   └── audit/
├── requirements.txt
├── .env.example
└── README.md
```

## Expected Google Sheet columns

Create a tab called `OutreachQueue` with this header row:

- `row_id`
- `full_name`
- `company`
- `linkedin_profile_url`
- `sales_nav_profile_url`
- `message_subject`
- `message_body`
- `status`
- `status_detail`
- `attempt_count`
- `last_attempt_at`
- `sent_at`
- `connection_state`
- `message_mode_used`
- `run_id`

Only rows with `status = pending` are picked up.

## Setup

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m playwright install chrome
   ```
3. Copy `.env.example` to `.env` and fill in your values.
4. Put your Google service account JSON at the path referenced by `GOOGLE_CREDENTIALS_PATH`.
5. Share the Google Sheet with the service account email.

## Run

```bash
python -m app.main
```

## Runtime flow

1. The browser opens.
2. You log into LinkedIn manually.
3. Press Enter in the terminal.
4. The app processes one pending row.
5. It prepares the draft.
6. You review the draft and click **Send** manually in the browser.
7. Return to the terminal and enter:
   - `s` for sent
   - `x` for skipped
   - `f` for failed

## Notes

- The LinkedIn and Sales Navigator selectors in this scaffold are intentionally conservative but will still require tuning as the UI changes.
- The app prefers the `linkedin_profile_url` already stored in the sheet. It only uses Sales Navigator search as a fallback when `sales_nav_profile_url` is missing.
- InMail length limits are configurable in `.env`.

