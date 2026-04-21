from __future__ import annotations

HEADER_ROW = 1
DEFAULT_READ_RANGE = "A1:Z"

REQUIRED_HEADERS = [
    "row_id",
    "full_name",
    "linkedin_profile_url",
    "message_body",
    "status",
    "attempt_count",
]

OUTPUT_HEADERS = [
    "status",
    "status_detail",
    "attempt_count",
    "last_attempt_at",
    "sent_at",
    "connection_state",
    "message_mode_used",
    "run_id",
]


__all__ = ["DEFAULT_READ_RANGE", "HEADER_ROW", "OUTPUT_HEADERS", "REQUIRED_HEADERS"]
