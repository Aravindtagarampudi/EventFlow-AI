
import json
from pathlib import Path
from agents.vendor_reply_model import VendorReply
from services.vendor_service import load_vendors

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "vendor_replies.json"
)


def save_vendor_reply(reply: VendorReply):
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            replies = json.load(file)
    else:
        replies = []

    replies.append(reply.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(replies, file, indent=4)

    return "Vendor reply saved successfully!"


def load_vendor_replies():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_vendor_service(vendor_id):
    vendors = load_vendors()

    for vendor in vendors:
        if vendor["vendor_id"] == vendor_id:
            return vendor["service"]

    return "Other"
