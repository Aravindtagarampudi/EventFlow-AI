
import json
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "vendor_selections.json"
)


def load_selections():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_selection(service, vendor_id, vendor_name):
    selections = load_selections()

    selections = [
        item for item in selections
        if item["service"] != service
    ]

    selections.append({
        "service": service,
        "vendor_id": vendor_id,
        "vendor_name": vendor_name
    })

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(selections, file, indent=4)

    return selections
