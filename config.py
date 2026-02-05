from dataclasses import dataclass
import os
from dotenv import load_dotenv


load_dotenv()


def _get_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    notion_token: str
    notion_database_id: str | None
    notion_page_id: str | None
    chrome_user_data_dir: str
    chrome_profile_dir: str | None
    chrome_binary: str | None
    headless: bool
    db_path: str
    run_timezone: str
    run_hour: int
    run_minute: int


def get_settings() -> Settings:
    notion_token = os.getenv("NOTION_TOKEN", "").strip()
    notion_database_id = os.getenv("NOTION_DATABASE_ID", "").strip() or None
    notion_page_id = os.getenv("NOTION_PAGE_ID", "").strip() or None
    chrome_user_data_dir = os.getenv("CHROME_USER_DATA_DIR", "").strip()
    chrome_profile_dir = os.getenv("CHROME_PROFILE_DIR", "").strip() or None
    chrome_binary = os.getenv("CHROME_BINARY", "").strip() or None
    headless = _get_bool(os.getenv("HEADLESS", "false"), default=False)
    db_path = os.getenv("DB_PATH", "referralradar.db").strip()
    run_timezone = os.getenv("RUN_TIMEZONE", "America/Los_Angeles").strip()
    run_hour = int(os.getenv("RUN_HOUR", "9"))
    run_minute = int(os.getenv("RUN_MINUTE", "0"))

    if not notion_token:
        raise ValueError("NOTION_TOKEN is required.")
    if not (notion_database_id or notion_page_id):
        raise ValueError("Set NOTION_DATABASE_ID or NOTION_PAGE_ID.")
    if not chrome_user_data_dir:
        raise ValueError("CHROME_USER_DATA_DIR is required.")

    return Settings(
        notion_token=notion_token,
        notion_database_id=notion_database_id,
        notion_page_id=notion_page_id,
        chrome_user_data_dir=chrome_user_data_dir,
        chrome_profile_dir=chrome_profile_dir,
        chrome_binary=chrome_binary,
        headless=headless,
        db_path=db_path,
        run_timezone=run_timezone,
        run_hour=run_hour,
        run_minute=run_minute,
    )
