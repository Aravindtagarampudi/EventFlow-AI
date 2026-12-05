
from telegram import Update
from telegram.ext import ContextTypes

from workflows.event_workflow import eventflow_app
from services.event_service import load_event
from services.vendor_service import load_vendors
from services.vendor_selection_service import (
    save_selection,
    load_selections
)


async def show_vendors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        event = load_event()

        if not event:
            await update.message.reply_text(
                "Please save your event details first using /confirm."
            )
            return

        services = event.get("required_services", [])
        message = "Vendor Recommendations\n\n"

        for service in services:
            result = eventflow_app.invoke({
                "task": "search_vendors",
                "service": service,
                "location": event["location"],
                "budget": event["budget"]
            })

            vendors = result.get("vendor_results", [])
            message += f"Service: {service}\n"

            if vendors:
                for vendor in vendors:
                    message += (
                        f"Vendor ID: {vendor['vendor_id']}\n"
                        f"Name: {vendor['name']}\n"
                        f"Listed price: ₹{vendor['price']}\n"
                        f"Demo rating: {vendor['rating']}/5\n\n"
                    )
            else:
                message += "No matching demo vendors found.\n\n"

        message += (
            "⚠️ DEMO DATA ONLY\n"
            "These are fictional sample vendors and prices. "
            "They are not verified real businesses or availability.\n\n"
            "To select a vendor, send /select V001."
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Vendor display error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't retrieve vendor recommendations."
        )


async def show_selections(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        selections = load_selections()

        if not selections:
            await update.message.reply_text(
                "You have not selected any vendors yet.\n"
                "Send /vendors to view recommendations."
            )
            return

        message = "Your Selected Vendors\n\n"

        for selection in selections:
            message += (
                f"Service: {selection['service']}\n"
                f"Vendor: {selection['vendor_name']}\n"
                f"Vendor ID: {selection['vendor_id']}\n\n"
            )

        message += "⚠️ These are demo selections, not confirmed bookings."

        await update.message.reply_text(message)

    except Exception as error:
        print("Selection display error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't retrieve your vendor selections."
        )


async def select_vendor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text(
            "Please provide a vendor ID.\nExample: /select V001"
        )
        return

    vendor_id = context.args[0].upper()

    try:
        event = load_event()
        vendors = load_vendors()

        if not event:
            await update.message.reply_text(
                "Please save your event details first."
            )
            return

        vendor = next(
            (
                item for item in vendors
                if item["vendor_id"].upper() == vendor_id
            ),
            None
        )

        if not vendor:
            await update.message.reply_text(
                "Invalid vendor ID. Please check /vendors."
            )
            return

        required_services = {
            str(service).strip().casefold()
            for service in event.get("required_services", [])
        }

        vendor_service = str(vendor["service"]).strip().casefold()

        if vendor_service not in required_services:
            await update.message.reply_text(
                "This vendor does not match your required services."
            )
            return

        if vendor["location"].strip().casefold() != event["location"].strip().casefold():
            await update.message.reply_text(
                "This vendor does not match your event location."
            )
            return

        if vendor["price"] > event["budget"]:
            await update.message.reply_text(
                "This vendor exceeds your event budget."
            )
            return

        if not vendor["available"]:
            await update.message.reply_text(
                "This vendor is marked unavailable in the demo database."
            )
            return

        save_selection(
            vendor["service"],
            vendor["vendor_id"],
            vendor["name"]
        )

        await update.message.reply_text(
            "Vendor selection saved successfully! 🎉\n\n"
            f"Service: {vendor['service']}\n"
            f"Vendor: {vendor['name']}\n"
            f"Vendor ID: {vendor['vendor_id']}\n\n"
            "This is a demo selection, not a confirmed booking."
        )

    except Exception as error:
        print("Vendor selection error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't save your vendor selection."
        )


async def approve_vendors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        event = load_event()
        selections = load_selections()

        if not event:
            await update.message.reply_text(
                "Please save your event details first."
            )
            return

        required_services = {
            str(service).strip().casefold()
            for service in event.get("required_services", [])
        }

        selected_services = {
            str(selection["service"]).strip().casefold()
            for selection in selections
        }

        missing_services = required_services - selected_services

        if missing_services:
            await update.message.reply_text(
                "Please select vendors for these services first:\n"
                + "\n".join(f"- {service}" for service in sorted(missing_services))
            )
            return

        approval_result = eventflow_app.invoke({
            "task": "process_approval",
            "customer_name": event["customer_name"],
            "approval_type": "Vendor Selection",
            "decision": "Approved",
            "comments": (
                "Customer approved selected vendors: "
                + ", ".join(
                    selection["vendor_name"]
                    for selection in selections
                )
            )
        })

        if approval_result.get("approval_details"):
            await update.message.reply_text(
                "Vendor selections approved successfully! 🎉\n\n"
                "Your approval has been recorded.\n"
                "The selected vendors are demo records.\n"
                "No enquiries have been sent and no bookings have been made.\n\n"
                "Next: /prepare_enquiries"
            )
        else:
            await update.message.reply_text(
                "Vendor approval could not be recorded."
            )

    except Exception as error:
        print("Vendor approval error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't process your vendor approval."
        )
