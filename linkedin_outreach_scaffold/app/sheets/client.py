from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from app.config import AppConfig
from app.models import OutreachRow, RowResult
from app.sheets.mapper import SheetMappingError, parse_row, validate_headers
from app.sheets.ranges import DEFAULT_READ_RANGE, OUTPUT_HEADERS

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

log = logging.getLogger(__name__)


class SheetsClient:
    def __init__(self, cfg: AppConfig):
        self.cfg = cfg
        credentials = Credentials.from_service_account_file(str(cfg.google_credentials_path), scopes=SCOPES)
        self.service = build("sheets", "v4", credentials=credentials, cache_discovery=False)
        self._headers: Optional[List[str]] = None
        self._header_index: Optional[dict[str, int]] = None

    @property
    def spreadsheet(self):
        return self.service.spreadsheets()

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_fixed(2),
        retry=retry_if_exception_type(Exception),
    )
    def fetch_pending_rows(self, limit: int) -> list[OutreachRow]:
        range_name = f"{self.cfg.sheet_name}!{DEFAULT_READ_RANGE}"
        response = self.spreadsheet.values().get(
            spreadsheetId=self.cfg.spreadsheet_id,
            range=range_name,
        ).execute()

        values: list[list[Any]] = response.get("values", [])
        if not values:
            return []

        headers = [str(value).strip() for value in values[0]]
        self._headers = headers
        self._header_index = validate_headers(headers)

        rows: list[OutreachRow] = []
        for idx, raw_row in enumerate(values[1:], start=2):
            try:
                row = parse_row(idx, headers, raw_row)
            except SheetMappingError:
                raise
            except Exception:
                log.warning("Skipping row %d due to unexpected parse error", idx, exc_info=True)
                continue

            if row.status == "pending":
                rows.append(row)
            if len(rows) >= limit:
                break
        return rows

    def _col_letter(self, one_based_index: int) -> str:
        result = ""
        index = one_based_index
        while index > 0:
            index, remainder = divmod(index - 1, 26)
            result = chr(65 + remainder) + result
        return result

    def _cell_range(self, row_number: int, header: str) -> str:
        if self._header_index is None:
            raise RuntimeError("Headers have not been loaded yet")
        one_based = self._header_index[header] + 1
        col = self._col_letter(one_based)
        return f"{self.cfg.sheet_name}!{col}{row_number}"

    def mark_row_processing(self, row: OutreachRow, run_id: str) -> None:
        result = RowResult(
            status="processing",
            status_detail="Row picked up for processing",
            last_attempt_at=self._utc_now(),
            run_id=run_id,
        )
        self.update_row_result(row, result, increment_attempt=True)

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_fixed(2),
        retry=retry_if_exception_type(Exception),
    )
    def update_row_result(self, row: OutreachRow, result: RowResult, *, increment_attempt: bool = False) -> None:
        if self._header_index is None:
            raise RuntimeError("Headers must be loaded before updating rows")

        updates: list[dict[str, Any]] = []
        data_map: dict[str, Any] = {
            "status": result.status,
            "status_detail": result.status_detail,
            "last_attempt_at": result.last_attempt_at or self._utc_now(),
            "sent_at": result.sent_at or "",
            "connection_state": result.connection_state or "",
            "message_mode_used": result.message_mode_used or "",
            "run_id": result.run_id or row.run_id or "",
        }

        next_attempt_count = row.attempt_count + 1 if increment_attempt else row.attempt_count
        data_map["attempt_count"] = next_attempt_count
        row.attempt_count = next_attempt_count
        row.status = result.status
        row.status_detail = result.status_detail
        row.last_attempt_at = data_map["last_attempt_at"]
        row.sent_at = data_map["sent_at"] or None
        row.connection_state = result.connection_state
        row.message_mode_used = result.message_mode_used
        row.run_id = data_map["run_id"] or None

        for header in OUTPUT_HEADERS:
            if header not in self._header_index:
                continue
            updates.append(
                {
                    "range": self._cell_range(row.row_number, header),
                    "values": [[data_map.get(header, "")]],
                }
            )

        self.spreadsheet.values().batchUpdate(
            spreadsheetId=self.cfg.spreadsheet_id,
            body={"valueInputOption": "RAW", "data": updates},
        ).execute()

    @staticmethod
    def _utc_now() -> str:
        return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


__all__ = ["SheetsClient"]
