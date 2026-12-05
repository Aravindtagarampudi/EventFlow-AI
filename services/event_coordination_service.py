
import json
from pathlib import Path

from services.event_service import load_event


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "event_progress.json"
)


def load_progress():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def update_progress(service, status, notes=""):
    event = load_event()

    if not event:
        return "Event details not found."

    allowed = [
        "Not Started",
        "Vendor Arrived",
        "In Progress",
        "Completed",
        "Delayed"
    ]

    if status not in allowed:
        return (
            "Invalid status. Use: Not Started, Vendor Arrived, "
            "In Progress, Completed, or Delayed."
        )

    progress = load_progress()

    record = {
        "event_name": event["event_name"],
        "service": service,
        "status": status,
        "notes": notes
    }

    updated = False

    for item in progress:
        if (
            item["event_name"] == event["event_name"]
            and item["service"].lower() == service.lower()
        ):
            item.update(record)
            updated = True
            break

    if not updated:
        progress.append(record)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(progress, file, indent=4)

    return "Event progress updated successfully."


def get_event_progress():
    return load_progress()
