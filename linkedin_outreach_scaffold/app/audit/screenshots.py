from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Page

from app.config import AppConfig
from app.models import OutreachRow


def screenshot_path(cfg: AppConfig, row: OutreachRow, suffix: str) -> Path:
    filename = f"row_{row.row_number}_{row.row_id}_{suffix}.png".replace("/", "_")
    return cfg.screenshots_dir / filename


def save_failure_screenshot(page: Page, cfg: AppConfig, row: OutreachRow, suffix: str = "failure") -> Path:
    path = screenshot_path(cfg, row, suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(path), full_page=True)
    return path


__all__ = ["save_failure_screenshot", "screenshot_path"]
