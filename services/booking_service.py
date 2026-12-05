
import json
from datetime import datetime
from pathlib import Path

from agents.booking_model import VendorBooking
from services.approval_service import load_approvals
from services.event_service import load_event
from services.vendor_confirmation_service import (
    get_vendor_confirmation
)


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "bookings.json"
)


def normalize_event_date(date_value):
    if not date_value:
        return None

    date_value = str(date_value).strip()

    formats = [
        "%Y-%m-%d",
        "%d %B %Y",
        "%d %b %Y"
    ]

    for date_format in formats:
        try:
            return datetime.strptime(
                date_value,
                date_format
            ).date()
        except ValueError:
            continue

    return None


def verify_vendor_confirmation(booking):

    confirmation = get_vendor_confirmation(
        booking.vendor_id
    )

    if not confirmation:
        return {
            "confirmed": False,
            "message": "Vendor confirmation record not found."
        }

    if confirmation.get("status") != "Confirmed":
        return {
            "confirmed": False,
            "message": "Vendor has not confirmed this booking."
        }

    booking_date = normalize_event_date(
        booking.event_date
    )

    confirmation_date = normalize_event_date(
        confirmation.get("event_date")
    )

    if not booking_date or booking_date != confirmation_date:
        return {
            "confirmed": False,
            "message": "Booking date does not match vendor confirmation."
        }

    if confirmation.get("service") != booking.service:
        return {
            "confirmed": False,
            "message": "Booking service does not match vendor confirmation."
        }

    if float(confirmation.get("agreed_price", 0)) != float(
        booking.agreed_price
    ):
        return {
            "confirmed": False,
            "message": "Booking price does not match vendor confirmation."
        }

    return {
        "confirmed": True,
        "message": "Vendor confirmation verified."
    }


def verify_final_proposal_approval():

    event = load_event()
    approvals = load_approvals()

    if not event:
        return {
            "approved": False,
            "message": "Event details not found."
        }

    proposal_approvals = [
        approval for approval in approvals
        if approval.get("customer_name") == event["customer_name"]
        and approval.get("approval_type") == "Final Proposal"
    ]

    if not proposal_approvals:
        return {
            "approved": False,
            "message": "Final proposal approval not found."
        }

    latest_proposal = proposal_approvals[-1]

    if latest_proposal.get("decision") != "Approved":
        return {
            "approved": False,
            "message": "Final proposal has not been approved. Booking is blocked."
        }

    return {
        "approved": True,
        "message": "Final proposal approval verified."
    }


def verify_booking_approval(booking):

    event = load_event()
    approvals = load_approvals()

    if not event:
        return {
            "approved": False,
            "message": "Event details not found."
        }

    expected_comments = (
        f"Customer approved booking for "
        f"{event['event_name']}. Vendor ID: "
        f"{booking.vendor_id}. Agreed price: "
        f"{booking.agreed_price:g}"
    )

    matching_approvals = [
        approval for approval in approvals
        if approval.get("customer_name") == event["customer_name"]
        and approval.get("approval_type") == "Booking"
        and approval.get("comments", "") == expected_comments
    ]

    if not matching_approvals:
        return {
            "approved": False,
            "message": "Customer booking approval not found."
        }

    latest_approval = matching_approvals[-1]

    if latest_approval.get("decision") != "Approved":
        return {
            "approved": False,
            "message": "Customer has not approved this booking."
        }

    return {
        "approved": True,
        "message": "Customer booking approval verified."
    }


def save_booking(booking: VendorBooking):

    vendor_check = verify_vendor_confirmation(booking)

    if not vendor_check["confirmed"]:
        return (
            "Booking blocked: "
            + vendor_check["message"]
        )

    proposal_check = verify_final_proposal_approval()

    if not proposal_check["approved"]:
        return (
            "Booking blocked: "
            + proposal_check["message"]
        )

    approval = verify_booking_approval(booking)

    if not approval["approved"]:
        return (
            "Booking blocked: "
            + approval["message"]
        )

    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            bookings = json.load(file)
    else:
        bookings = []

    new_date = normalize_event_date(booking.event_date)

    for existing in bookings:
        existing_date = normalize_event_date(
            existing.get("event_date")
        )

        if (
            existing.get("vendor_id") == booking.vendor_id
            and existing.get("service") == booking.service
            and new_date is not None
            and existing_date == new_date
        ):
            return (
                "Booking blocked: "
                "A booking record already exists for this vendor, "
                "date and service."
            )

    bookings.append(booking.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(bookings, file, indent=4)

    return "Booking record saved successfully!"


def load_bookings():

    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)
