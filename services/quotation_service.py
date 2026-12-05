import json
from pathlib import Path
from agents.booking_model import VendorQuotation

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "quotations.json"


def save_quotation(quotation: VendorQuotation):
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            quotations = json.load(file)
    else:
        quotations = []

    quotations.append(quotation.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(quotations, file, indent=4)

    return "Vendor quotation saved successfully!"


def load_quotations():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)