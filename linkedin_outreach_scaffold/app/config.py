from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load .env file explicitly
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    spreadsheet_id: str = Field(alias="SPREADSHEET_ID")
    sheet_name: str = Field(default="OutreachQueue", alias="SHEET_NAME")
    google_credentials_path: Path = Field(default="service-account.json", alias="GOOGLE_CREDENTIALS_PATH")

    browser_channel: str = Field(default="chrome", alias="BROWSER_CHANNEL")
    user_data_dir: Path = Field(default=Path("./.pw-user-data"), alias="USER_DATA_DIR")
    headless: bool = Field(default=False, alias="HEADLESS")

    linkedin_home_url: str = "https://www.linkedin.com/feed/"
    sales_nav_home_url: str = "https://www.linkedin.com/sales/home"

    max_rows_per_run: int = Field(default=20, alias="MAX_ROWS_PER_RUN")
    action_timeout_ms: int = Field(default=15000, alias="ACTION_TIMEOUT_MS")
    navigation_timeout_ms: int = Field(default=30000, alias="NAVIGATION_TIMEOUT_MS")

    inmail_subject_max: int = Field(default=200, alias="INMAIL_SUBJECT_MAX")
    inmail_body_max: int = Field(default=1900, alias="INMAIL_BODY_MAX")

    screenshots_dir: Path = Field(default=Path("./artifacts/screenshots"), alias="SCREENSHOTS_DIR")
    logs_dir: Path = Field(default=Path("./artifacts/logs"), alias="LOGS_DIR")

    def prepare_directories(self) -> None:
        self.user_data_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


__all__ = ["AppConfig"]
