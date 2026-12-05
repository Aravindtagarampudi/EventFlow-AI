
from telegram import Update
from telegram.ext import ContextTypes

from agents.booking_model import VendorBooking
from agents.approval_model import CustomerApproval

from services.approval_service import (
    save_approval
)

from services.booking_service import (
    load_bookings,
    verify_vendor_confirmation,
    verify_final_proposal_approval,
    verify_booking_approval,
    normalize_event_date
)

from services.event_service import load_event

from services.vendor_confirmation_service import (
    get_vendor_confirmation
)

from agents.booking_agent import booking_agent


async def show_bookings(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    bookings = load_bookings()

    if not bookings:
        await update.message.reply_text(
            "No booking records found."
        )
        return

    message = "EVENTFLOW AI BOOKING RECORDS\n\n"

    for booking in bookings:
        message += (
            f"Vendor ID: {booking['vendor_id']}\n"
            f"Event Date: {booking['event_date']}\n"
            f"Service: {booking['service']}\n"
            f"Agreed Price: Rs. {booking['agreed_price']}\n"
            f"Status: {booking['status']}\n\n"
        )

    await update.message.reply_text(message)


async def approve_booking(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Usage: /approve_booking V001"
        )
        return

    vendor_id = context.args[0].upper()

    event = load_event()

    if not event:
        await update.message.reply_text(
            "Booking approval blocked: Event details not found."
        )
        return

    confirmation = get_vendor_confirmation(vendor_id)

    if not confirmation:
        await update.message.reply_text(
            "Booking approval blocked: Vendor confirmation not found."
        )
        return

    if confirmation.get("event_name") != event.get("event_name"):
        await update.message.reply_text(
            "Booking approval blocked: Vendor confirmation "
            "does not match the current event."
        )
        return

    booking = VendorBooking(
        vendor_id=vendor_id,
        event_date=confirmation["event_date"],
        service=confirmation["service"],
        agreed_price=confirmation["agreed_price"]
    )

    vendor_check = verify_vendor_confirmation(booking)

    if not vendor_check["confirmed"]:
        await update.message.reply_text(
            "Booking approval blocked: "
            + vendor_check["message"]
        )
        return

    proposal_check = verify_final_proposal_approval()

    if not proposal_check["approved"]:
        await update.message.reply_text(
            "Booking approval blocked: "
            + proposal_check["message"]
        )
        return

    existing_bookings = load_bookings()

    booking_date = normalize_event_date(
        booking.event_date
    )

    for existing in existing_bookings:
        existing_date = normalize_event_date(
            existing.get("event_date")
        )

        if (
            existing.get("vendor_id") == vendor_id
            and existing.get("service") == booking.service
            and booking_date is not None
            and existing_date == booking_date
        ):
            await update.message.reply_text(
                "Booking approval blocked: A booking record "
                "already exists for this vendor, date and service."
            )
            return

    comments = (
        f"Customer approved booking for "
        f"{event['event_name']}. Vendor ID: "
        f"{vendor_id}. Agreed price: "
        f"{booking.agreed_price:g}"
    )

    approval = CustomerApproval(
        customer_name=event["customer_name"],
        approval_type="Booking",
        decision="Approved",
        comments=comments
    )

    result = save_approval(approval)

    await update.message.reply_text(
        "CUSTOMER BOOKING APPROVAL RECORDED\n\n"
        f"Vendor ID: {vendor_id}\n"
        f"Service: {booking.service}\n"
        f"Agreed Price: Rs. {booking.agreed_price:g}\n"
        f"Result: {result}\n\n"
        "This is an approval record, not a confirmed booking. "
        "Use /book_vendor to attempt booking after approval."
    )


async def book_vendor(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Usage: /book_vendor V001"
        )
        return

    vendor_id = context.args[0].upper()

    event = load_event()

    if not event:
        await update.message.reply_text(
            "Booking blocked: Event details not found."
        )
        return

    confirmation = get_vendor_confirmation(vendor_id)

    if not confirmation:
        await update.message.reply_text(
            "Booking blocked: Vendor confirmation not found."
        )
        return

    if confirmation.get("event_name") != event.get("event_name"):
        await update.message.reply_text(
            "Booking blocked: Vendor confirmation "
            "does not match the current event."
        )
        return

    result = booking_agent({
        "vendor_id": vendor_id,
        "event_date": confirmation["event_date"],
        "service": confirmation["service"],
        "agreed_price": confirmation["agreed_price"],
        "booking_status": "Pending"
    })

    await update.message.reply_text(
        "BOOKING RESULT\n\n"
        f"Vendor ID: {vendor_id}\n"
        f"Service: {confirmation['service']}\n"
        f"Result: {result['status']}"
    )
