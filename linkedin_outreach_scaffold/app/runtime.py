from __future__ import annotations

from datetime import datetime
from uuid import uuid4


def make_run_id() -> str:
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    return f"run_{stamp}_{uuid4().hex[:8]}"


__all__ = ["make_run_id"]
