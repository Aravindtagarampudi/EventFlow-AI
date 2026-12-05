
import json
from pathlib import Path
from datetime import datetime, timedelta

from services.event_service import load_event


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "event_schedule.json"
)


def generate_schedule():

    event = load_event()

    if not event:
        return {
            "status": "Failed",
            "message": "Event details not found."
        }

    date_formats = [
        "%d %B %Y",
        "%d %b %Y",
        "%Y-%m-%d"
    ]

    event_date = None

    for date_format in date_formats:
        try:
            event_date = datetime.strptime(
                event["event_date"],
                date_format
            ).date()
            break
        except ValueError:
            continue

    if not event_date:
        return {
            "status": "Failed",
            "message": "Invalid event date."
        }

    services = event.get("required_services", [])

    schedule = [
        {
            "date": (event_date - timedelta(days=7)).isoformat(),
            "activity": "Review event requirements and budget",
            "status": "Planned",
            "time": "To be finalized"
        },
        {
            "date": (event_date - timedelta(days=1)).isoformat(),
            "activity": "Check vendor confirmations and preparations",
            "status": "Pending Confirmation",
            "time": "To be finalized"
        }
    ]

    for service in services:
        schedule.append({
            "date": event_date.isoformat(),
            "activity": f"{service} preparation and coordination",
            "status": "Pending Confirmation",
            "time": "To be finalized"
        })

    schedule.extend([
        {
            "date": event_date.isoformat(),
            "activity": "Event setup and final inspection",
            "status": "Planned",
            "time": "To be finalized"
        },
        {
            "date": event_date.isoformat(),
            "activity": "Event execution and coordination",
            "status": "Planned",
            "time": "To be finalized"
        },
        {
            "date": event_date.isoformat(),
            "activity": "Service completion and customer feedback",
            "status": "Planned",
            "time": "After event"
        }
    ])

    result = {
        "event_name": event["event_name"],
        "event_date": event["event_date"],
        "location": event["location"],
        "schedule_status": "DRAFT",
        "warning": "Demo planning schedule. Vendor bookings and timings are not confirmed.",
        "schedule": schedule
    }

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    return {
        "status": "Schedule generated successfully",
        "schedule": result
    }


def load_schedule():

    if not DATA_FILE.exists():
        return None

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)
