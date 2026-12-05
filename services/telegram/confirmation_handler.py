
import json
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from services.vendor_confirmation_service import (
    load_vendor_confirmations
)

from workflows.event_workflow import eventflow_app


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "event_data.json"
)


def load_event_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


async def show_vendor_confirmations(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    confirmations = load_vendor_confirmations()

    if not confirmations:
        await update.message.reply_text(
            "No vendor confirmations have been recorded yet."
        )
        return

    message = "VENDOR CONFIRMATION STATUS\n\n"
    message += "Note: Sample records may be simulated.\n\n"

    for item in confirmations:
        message += (
            f"Vendor ID: {item['vendor_id']}\n"
            f"Event: {item['event_name']}\n"
            f"Service: {item['service']}\n"
            f"Date: {item['event_date']}\n"
            f"Agreed Price: Rs. {item['agreed_price']:,.2f}\n"
            f"Status: {item['status']}\n"
            f"Services: {item['confirmed_services']}\n\n"
        )

    await update.message.reply_text(message)


async def record_simulated_confirmation(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if len(context.args) < 4:
        await update.message.reply_text(
            "Usage:\n"
            "/record_confirmation V003 Pending 12000 Decoration setup\n\n"
            "This command records SIMULATED test data only."
        )
        return

    vendor_id = context.args[0].upper()
    status = context.args[1].capitalize()

    if status not in ["Pending", "Confirmed", "Rejected"]:
        await update.message.reply_text(
            "Status must be Pending, Confirmed, or Rejected."
        )
        return

    try:
        agreed_price = float(context.args[2])

        if agreed_price <= 0:
            raise ValueError

    except ValueError:
        await update.message.reply_text(
            "Please enter a valid positive agreed price."
        )
        return

    confirmed_services = " ".join(context.args[3:])

    try:
        event_data = load_event_data()

        result = eventflow_app.invoke({
            "task": "process_vendor_confirmation",
            "vendor_id": vendor_id,
            "event_name": event_data["event_name"],
            "event_date": event_data["event_date"],
            "event_time": None,
            "service": next(
                (
                    service
                    for service in event_data["required_services"]
                    if service.lower() in confirmed_services.lower()
                ),
                confirmed_services
            ),
            "confirmed_services": confirmed_services,
            "agreed_price": agreed_price,
            "status": status,
            "confirmation_message": (
                "SIMULATED vendor confirmation for testing only."
            )
        })

        confirmation = result.get(
            "vendor_confirmation_details", {}
        )

        await update.message.reply_text(
            "SIMULATED VENDOR CONFIRMATION RECORDED\n\n"
            f"Vendor ID: {confirmation.get('vendor_id')}\n"
            f"Service: {confirmation.get('service')}\n"
            f"Date: {confirmation.get('event_date')}\n"
            f"Agreed Price: Rs. {agreed_price:,.2f}\n"
            f"Status: {confirmation.get('status')}\n\n"
            "This is test data only. No real vendor was contacted "
            "and no booking was made."
        )

    except Exception as error:
        print("Confirmation error:", error)

        await update.message.reply_text(
            "Could not record the confirmation. "
            "Please check the event data and try again."
        )
