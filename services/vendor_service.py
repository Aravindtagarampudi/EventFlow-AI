import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "vendor_data.json"


def load_vendors():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def search_vendors(service, location, max_budget):
    vendors = load_vendors()

    results = []

    for vendor in vendors:
        if (
            vendor["service"].lower() == service.lower()
            and vendor["location"].lower() == location.lower()
            and vendor["price"] <= max_budget
            and vendor["available"] is True
        ):
            results.append(vendor)

    return results