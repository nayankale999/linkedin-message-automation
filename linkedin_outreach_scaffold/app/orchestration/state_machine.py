from __future__ import annotations

from app.models import RowResult


def processing_result(run_id: str) -> RowResult:
    return RowResult(
        status="processing",
        status_detail="Row picked up for processing",
        run_id=run_id,
    )


def waiting_result(detail: str, connection_state: str, message_mode_used: str, run_id: str) -> RowResult:
    return RowResult(
        status="draft_ready_waiting_user",
        status_detail=detail,
        connection_state=connection_state,
        message_mode_used=message_mode_used,
        run_id=run_id,
    )


def sent_result(detail: str, connection_state: str, message_mode_used: str, run_id: str, sent_at: str) -> RowResult:
    return RowResult(
        status="sent",
        status_detail=detail,
        connection_state=connection_state,
        message_mode_used=message_mode_used,
        run_id=run_id,
        sent_at=sent_at,
    )


def terminal_result(status: str, detail: str, run_id: str, connection_state: str | None = None, message_mode_used: str | None = None) -> RowResult:
    return RowResult(
        status=status,  # type: ignore[arg-type]
        status_detail=detail,
        connection_state=connection_state,
        message_mode_used=message_mode_used,
        run_id=run_id,
    )


__all__ = ["processing_result", "sent_result", "terminal_result", "waiting_result"]
