from __future__ import annotations

from typing import Any

from app.models import OutreachRow
from app.sheets.ranges import REQUIRED_HEADERS


class SheetMappingError(RuntimeError):
    pass


def _normalize_headers(headers: list[str]) -> dict[str, int]:
    return {header.strip(): idx for idx, header in enumerate(headers) if header.strip()}


def validate_headers(headers: list[str]) -> dict[str, int]:
    index_map = _normalize_headers(headers)
    missing = [header for header in REQUIRED_HEADERS if header not in index_map]
    if missing:
        raise SheetMappingError(f"Missing required headers: {', '.join(missing)}")
    return index_map


def parse_row(row_number: int, headers: list[str], raw_values: list[Any]) -> OutreachRow:
    index_map = validate_headers(headers)

    def get_value(header: str) -> str | None:
        idx = index_map.get(header)
        if idx is None or idx >= len(raw_values):
            return None
        value = raw_values[idx]
        if value is None:
            return None
        return str(value).strip()

    return OutreachRow(
        row_number=row_number,
        row_id=get_value("row_id") or "",
        full_name=get_value("full_name") or "",
        company=get_value("company"),
        linkedin_profile_url=get_value("linkedin_profile_url") or "",
        sales_nav_profile_url=get_value("sales_nav_profile_url"),
        message_subject=get_value("message_subject"),
        message_body=get_value("message_body") or "",
        status=(get_value("status") or "pending"),
        status_detail=get_value("status_detail"),
        attempt_count=int(get_value("attempt_count") or 0),
        last_attempt_at=get_value("last_attempt_at"),
        sent_at=get_value("sent_at"),
        connection_state=get_value("connection_state"),
        message_mode_used=get_value("message_mode_used"),
        run_id=get_value("run_id"),
    )


__all__ = ["SheetMappingError", "parse_row", "validate_headers"]
