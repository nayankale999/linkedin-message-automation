from __future__ import annotations

from pathlib import Path

from playwright.sync_api import Page


def save_screenshot(page: Page, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(path), full_page=True)


def print_user_gate(message: str) -> None:
    print("\n" + "=" * 72)
    print(message)
    print("=" * 72 + "\n")


__all__ = ["print_user_gate", "save_screenshot"]
