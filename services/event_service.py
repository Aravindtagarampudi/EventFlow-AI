import json
from pathlib import Path
from agents.event_model import EventRequirements

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "event_data.json"


def save_event(event: EventRequirements):
    event_data = event.model_dump()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(event_data, file, indent=4)

    return "Event details saved successfully!"


def load_event():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)