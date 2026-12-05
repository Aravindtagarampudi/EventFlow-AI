import json
from pathlib import Path
from agents.booking_model import VendorEnquiry

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "enquiries.json"


def save_enquiry(enquiry: VendorEnquiry):
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            enquiries = json.load(file)
    else:
        enquiries = []

    enquiries.append(enquiry.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(enquiries, file, indent=4)

    return "Vendor enquiry saved successfully!"


def load_enquiries():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)