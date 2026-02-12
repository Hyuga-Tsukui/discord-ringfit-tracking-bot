import base64
import datetime
import json
import logging
import os

import gspread
from google.oauth2.service_account import Credentials

SPREADSHEET_ID = os.environ["GOOGLE_SPREADSHEET_ID"]
SHEET_NAME = "logs"

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

logger = logging.getLogger(__name__)


def _load_creds():
    b64 = os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]
    sa_json = base64.b64decode(b64).decode("utf-8")
    info = json.loads(sa_json)
    return Credentials.from_service_account_info(info, scopes=SCOPES)


def write_record(json_data: dict):
    logger.info(f"write_record: {json_data}")
    creds = _load_creds()
    gc = gspread.authorize(creds)
    sheet = gc.open_by_key(SPREADSHEET_ID).worksheet(SHEET_NAME)

    today = datetime.date.today().strftime("%Y-%m-%d")

    activity_seconds = json_data.get("activity_seconds")
    row = [
        today,
        activity_seconds,
        json_data.get("calories_kcal"),
        json_data.get("distance_km"),
        (activity_seconds / 86400 if activity_seconds is not None else None),
    ]
    sheet.append_row(row)


# ✔ 単体テスト用
if __name__ == "__main__":
    test_data = {
        "activity_seconds": 420,
        "calories_kcal": 26.19,
        "distance_km": 0.6,
    }

    write_record(test_data)

    print("write success")
