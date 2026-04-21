from __future__ import annotations

from playwright.sync_api import Page


def annotate_page(page: Page, banner_text: str) -> None:
    script = """
    (text) => {
      const existing = document.getElementById('cgpt-linkedin-helper-banner');
      if (existing) existing.remove();
      const banner = document.createElement('div');
      banner.id = 'cgpt-linkedin-helper-banner';
      banner.textContent = text;
      banner.style.position = 'fixed';
      banner.style.top = '12px';
      banner.style.right = '12px';
      banner.style.zIndex = '2147483647';
      banner.style.background = '#111827';
      banner.style.color = '#ffffff';
      banner.style.padding = '10px 14px';
      banner.style.borderRadius = '8px';
      banner.style.fontFamily = 'Arial, sans-serif';
      banner.style.fontSize = '13px';
      banner.style.boxShadow = '0 4px 16px rgba(0,0,0,0.2)';
      document.body.appendChild(banner);
    }
    """
    page.evaluate(script, banner_text)


__all__ = ["annotate_page"]
