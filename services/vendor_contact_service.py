
import json
from pathlib import Path

from agents.booking_model import VendorContact


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "vendor_contacts.json"
)


def load_vendor_contacts():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_vendor_contacts(contacts):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(contacts, file, indent=4)


def save_vendor_contact(contact: VendorContact):
    contacts = load_vendor_contacts()

    contact_data = contact.model_dump()

    contacts = [
        item for item in contacts
        if item["vendor_id"] != contact.vendor_id
    ]

    contacts.append(contact_data)

    save_vendor_contacts(contacts)

    return "Vendor contact saved successfully!"


def get_vendor_contact(vendor_id: str):
    contacts = load_vendor_contacts()

    for contact in contacts:
        if contact["vendor_id"] == vendor_id:
            return contact

    return None


def approve_contact_sharing(vendor_id: str):
    contacts = load_vendor_contacts()

    for contact in contacts:

        if contact["vendor_id"] == vendor_id:

            # Record explicit customer approval.
            contact["customer_approval"] = "Approved"

            # Reset sharing until every condition is satisfied.
            contact["shared_with_customer"] = False

            if contact["verification_status"] != "Verified":
                save_vendor_contacts(contacts)
                return "Cannot share: Contact is not verified."

            if not contact["vendor_consent_to_share"]:
                save_vendor_contacts(contacts)
                return "Cannot share: Vendor consent is missing."

            if not contact.get("phone_number") and not contact.get("email"):
                save_vendor_contacts(contacts)
                return "Cannot share: No contact details are available."

            contact["shared_with_customer"] = True

            save_vendor_contacts(contacts)

            return "Vendor contact successfully authorized for sharing."

    return "Vendor contact not found."


def reject_contact_sharing(vendor_id: str):
    contacts = load_vendor_contacts()

    for contact in contacts:

        if contact["vendor_id"] == vendor_id:
            contact["customer_approval"] = "Rejected"
            contact["shared_with_customer"] = False

            save_vendor_contacts(contacts)

            return "Customer rejected contact sharing."

    return "Vendor contact not found."


def get_shareable_vendor_contact(vendor_id: str):
    contact = get_vendor_contact(vendor_id)

    if not contact:
        return None

    if not contact.get("shared_with_customer", False):
        return None

    if contact.get("verification_status") != "Verified":
        return None

    if not contact.get("vendor_consent_to_share", False):
        return None

    if contact.get("customer_approval") != "Approved":
        return None

    if not contact.get("phone_number") and not contact.get("email"):
        return None

    return contact
