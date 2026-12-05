
import json
from pathlib import Path

from agents.booking_model import VendorConfirmation


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "vendor_confirmations.json"
)


def save_vendor_confirmation(
    confirmation: VendorConfirmation
):
    confirmations = load_vendor_confirmations()

    confirmation_data = confirmation.model_dump()

    confirmations = [
        item for item in confirmations
        if item["vendor_id"] != confirmation.vendor_id
    ]

    confirmations.append(confirmation_data)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(confirmations, file, indent=4)

    return "Vendor confirmation saved successfully!"


def load_vendor_confirmations():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_vendor_confirmation(vendor_id):
    confirmations = load_vendor_confirmations()

    for confirmation in confirmations:
        if confirmation["vendor_id"] == vendor_id:
            return confirmation

    return None
