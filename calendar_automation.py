import argparse
import datetime
import json
import os
import pickle
import re
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Known short timezone labels mapped to canonical zone IDs.
TIMEZONE_MAP: Dict[str, str] = {
    "IST": "Asia/Kolkata",
    "UTC": "Etc/UTC",
    "PST": "America/Los_Angeles",
    "PDT": "America/Los_Angeles",
    "EST": "America/New_York",
    "EDT": "America/New_York",
}

DEFAULT_MEETINGS: List[Tuple[str, str]] = [
    ("standup", "10:00"),
    ("manager_1on1", "15:00"),
    ("team_welcome", "17:00"),
]

MEETING_SUMMARY_MAP = {
    "standup": "Day 1 Standup - {name}",
    "manager_1on1": "Manager 1:1 - {name}",
    "team_welcome": "Team Welcome - {name}",
}

MEETING_DURATION_MINUTES = {
    "standup": 30,
    "manager_1on1": 45,
    "team_welcome": 60,
}


def extract_required(text: str, pattern: str, field_name: str) -> str:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL | re.MULTILINE)
    if not match:
        raise ValueError(f"Missing required field: {field_name}")
    return match.group(1).strip()


def parse_markdown_config(config_path: str) -> Dict[str, object]:
    with open(config_path, "r", encoding="utf-8") as config_file:
        text = config_file.read()

    employee_name = extract_required(
        text,
        r"employee:\s*[\r\n]+(?:[ \t]+.*[\r\n]+)*?[ \t]+name:\s*(.+)",
        "employee.name",
    )
    start_date = extract_required(
        text,
        r"employee:\s*[\r\n]+(?:[ \t]+.*[\r\n]+)*?[ \t]+start_date:\s*(.+)",
        "employee.start_date",
    )
    timezone_name = resolve_timezone(
        extract_required(
            text,
            r"calendar:\s*[\r\n]+(?:[ \t]+.*[\r\n]+)*?[ \t]+timezone:\s*(.+)",
            "calendar.timezone",
        )
    )

    meetings: List[Tuple[str, str]] = []
    for meeting_match in re.finditer(
        r"-\s*type:\s*([^\r\n]+)\s*[\r\n]+\s*time:\s*([^\r\n]+)",
        text,
        flags=re.IGNORECASE,
    ):
        meeting_type = meeting_match.group(1).strip()
        meeting_time = meeting_match.group(2).strip()
        meetings.append((meeting_type, meeting_time))

    if not meetings:
        meetings = DEFAULT_MEETINGS

    return {
        "employee_name": employee_name,
        "start_date": start_date,
        "timezone_name": timezone_name,
        "meetings": meetings,
    }


def parse_json_config(config_path: str) -> Dict[str, object]:
    with open(config_path, "r", encoding="utf-8") as config_file:
        data = json.load(config_file)

    employee = data.get("employee", {})
    calendar = data.get("calendar", {})
    employee_name = employee.get("name")
    start_date = employee.get("start_date")
    timezone_name = resolve_timezone(calendar.get("timezone", "UTC"))

    if not employee_name:
        raise ValueError("Missing required field: employee.name")
    if not start_date:
        raise ValueError("Missing required field: employee.start_date")

    meetings: List[Tuple[str, str]] = []
    raw_meetings = calendar.get("meetings", [])
    for item in raw_meetings:
        meeting_type = str(item.get("type", "")).strip()
        meeting_time = str(item.get("time", "")).strip()
        if meeting_type and meeting_time:
            meetings.append((meeting_type, meeting_time))

    if not meetings:
        meetings = DEFAULT_MEETINGS

    return {
        "employee_name": employee_name,
        "start_date": start_date,
        "timezone_name": timezone_name,
        "meetings": meetings,
    }


def resolve_timezone(timezone_input: str) -> str:
    candidate = str(timezone_input).strip()
    if candidate in TIMEZONE_MAP:
        return TIMEZONE_MAP[candidate]
    if "/" in candidate:
        return candidate
    return "Etc/UTC"


def authenticate():
    creds = None
    token_path = os.path.join(BASE_DIR, "token.pickle")
    credentials_path = os.path.join(BASE_DIR, "credentials.json")

    if os.path.exists(token_path):
        with open(token_path, "rb") as token_file:
            creds = pickle.load(token_file)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as token_file:
            pickle.dump(creds, token_file)

    return creds


def build_event_time(
    start_date: str, meeting_time: str, timezone_name: str, duration_minutes: int
) -> Tuple[str, str]:
    event_date = datetime.date.fromisoformat(start_date)
    hour, minute = [int(part) for part in meeting_time.split(":", 1)]
    tz = ZoneInfo(timezone_name)
    start_dt = datetime.datetime.combine(
        event_date, datetime.time(hour=hour, minute=minute), tzinfo=tz
    )
    end_dt = start_dt + datetime.timedelta(minutes=duration_minutes)
    return start_dt.isoformat(), end_dt.isoformat()


def create_event(service, summary: str, start_time: str, end_time: str, timezone_name: str) -> str:
    event = {
        "summary": summary,
        "start": {
            "dateTime": start_time,
            "timeZone": timezone_name,
        },
        "end": {
            "dateTime": end_time,
            "timeZone": timezone_name,
        },
    }

    created = service.events().insert(calendarId="primary", body=event).execute()
    return created.get("htmlLink", "")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create onboarding calendar events from employee config"
    )
    parser.add_argument(
        "--config",
        default=os.path.join(BASE_DIR, "employee_config.md"),
        help="Path to markdown employee config file",
    )
    parser.add_argument(
        "--config-json",
        default=None,
        help="Path to JSON employee config file",
    )
    args = parser.parse_args()

    if args.config_json:
        config = parse_json_config(args.config_json)
    else:
        config = parse_markdown_config(args.config)

    timezone_name = config["timezone_name"]

    creds = authenticate()
    service = build("calendar", "v3", credentials=creds)

    created_events = []
    for meeting_type, meeting_time in config["meetings"]:
        summary_template = MEETING_SUMMARY_MAP.get(meeting_type, "Onboarding: {name}")
        duration = MEETING_DURATION_MINUTES.get(meeting_type, 30)
        start_iso, end_iso = build_event_time(
            config["start_date"], meeting_time, timezone_name, duration
        )
        summary = summary_template.format(name=config["employee_name"])
        link = create_event(service, summary, start_iso, end_iso, timezone_name)
        created_events.append(
            {
                "type": meeting_type,
                "summary": summary,
                "start": start_iso,
                "end": end_iso,
                "link": link,
            }
        )

    print("CREATED_EVENTS_COUNT=" + str(len(created_events)))
    print(json.dumps({"created_events": created_events}, ensure_ascii=True))


if __name__ == "__main__":
    main()
