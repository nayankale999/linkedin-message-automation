from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, HttpUrl, field_validator


Status = Literal[
    "pending",
    "processing",
    "draft_ready_waiting_user",
    "sent",
    "manual_review",
    "failed",
    "skipped",
]

ConnectionState = Literal["1st_degree", "not_connected", "unknown"]
MessageMode = Literal["linkedin_message", "sales_nav_inmail", "profile_inmail"]


class OutreachRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    row_number: int
    row_id: str
    full_name: str
    company: Optional[str] = None
    linkedin_profile_url: HttpUrl
    sales_nav_profile_url: Optional[HttpUrl] = None
    message_subject: Optional[str] = None
    message_body: str
    status: Status = "pending"
    status_detail: Optional[str] = None
    attempt_count: int = 0
    last_attempt_at: Optional[str] = None
    sent_at: Optional[str] = None
    connection_state: Optional[ConnectionState] = None
    message_mode_used: Optional[MessageMode] = None
    run_id: Optional[str] = None

    @field_validator("row_id", "full_name", "message_body")
    @classmethod
    def _must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be blank")
        return stripped

    @field_validator("message_subject")
    @classmethod
    def _normalize_subject(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None

    def now_iso(self) -> str:
        return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


class RowResult(BaseModel):
    status: Status
    status_detail: str
    connection_state: Optional[ConnectionState] = None
    message_mode_used: Optional[MessageMode] = None
    last_attempt_at: Optional[str] = None
    sent_at: Optional[str] = None
    run_id: Optional[str] = None


__all__ = [
    "ConnectionState",
    "MessageMode",
    "OutreachRow",
    "RowResult",
    "Status",
]
