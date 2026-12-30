import os
from dotenv import load_dotenv

load_dotenv()

QUESTIONS = [
    "What tasks did you complete today?",
    "What tasks do you plan to work on tomorrow?",
]


def _ids(value):
    return [u.strip() for u in value.split(",") if u.strip()]


def get_config():
    config = {
        "slack_token": os.getenv("SLACK_BOT_TOKEN", "").strip(),
        "monday_api_key": os.getenv("MONDAY_API_KEY", "").strip(),
        "board_id": os.getenv("MONDAY_BOARD_ID", "").strip(),
        "group_channel_id": os.getenv("GROUP_CHANNEL_ID", "").strip(),
        "admin_user_id": os.getenv("ADMIN_USER_ID", "").strip(),
        "test_user_ids": _ids(os.getenv("TEST_USER_IDS", "")),
        "group_reminder_seconds": int(os.getenv("GROUP_REMINDER_SECONDS", "1800")),
        "dm_reminder_seconds": int(os.getenv("DM_REMINDER_SECONDS", "3600")),
        "admin_alert_seconds": int(os.getenv("ADMIN_ALERT_SECONDS", "5400")),
    }
    required = ("slack_token", "monday_api_key", "board_id",
                "group_channel_id", "admin_user_id")
    missing = [k for k in required if not config[k]]
    if missing:
        raise SystemExit(f"Missing values in .env: {', '.join(missing)}")
    return config