from __future__ import annotations

import structlog

logger = structlog.get_logger()


def log_event(event_name: str, **kwargs) -> None:
    logger.info(event_name, **kwargs)


__all__ = ["log_event", "logger"]
