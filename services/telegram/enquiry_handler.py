from telegram import Update
from telegram.ext import ContextTypes

from services.event_service import load_event
from services.enquiry_workflow_service import (
    generate_enquiry_drafts,
    send_approved_enquiries
)
from workflows.event_workflow import eventflow_app


async def prepare_enquiries(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        result = generate_enquiry_drafts()
        drafts = result.get("drafts", [])

        if not drafts:
            await update.message.reply_text(
                result.get("status", "No enquiry drafts available.")
            )
            return

        message = "Vendor Enquiry Drafts\n\n"

        for draft in drafts:
            message += (
                f"Service: {draft['service']}\n"
                f"Vendor ID: {draft['vendor_id']}\n"
                f"Status: {draft['status']}\n\n"
                f"{draft['message']}\n\n"
                "--------------------\n\n"
            )

        message += (
            "These are draft messages only.\n"
            "No emails or vendor messages have been sent.\n\n"
            "Approve: /approve_enquiries\n"
            "Reject: /reject_enquiries"
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Enquiry preparation error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't prepare the enquiry drafts."
        )


async def approve_enquiries(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        result = generate_enquiry_drafts()
        drafts = result.get("drafts", [])

        if not drafts:
            await update.message.reply_text(
                "No enquiry drafts are available for approval."
            )
            return

        event = load_event()

        approval_result = eventflow_app.invoke({
            "task": "process_approval",
            "customer_name": event["customer_name"],
            "approval_type": "Vendor Enquiry",
            "decision": "Approved",
            "comments": (
                f"Customer approved enquiry drafts for "
                f"{event['event_name']}. "
                f"Vendor IDs: "
                f"{', '.join(draft['vendor_id'] for draft in drafts)}"
            )
        })

        if approval_result.get("approval_details"):
            await update.message.reply_text(
                "Vendor enquiry drafts approved successfully! 🎉\n\n"
                "Your approval has been recorded.\n"
                "The enquiries are still drafts.\n"
                "No emails or vendor messages have been sent."
            )
        else:
            await update.message.reply_text(
                "Could not record your approval."
            )

    except Exception as error:
        print("Enquiry approval error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't process your enquiry approval."
        )


async def reject_enquiries(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        result = generate_enquiry_drafts()
        drafts = result.get("drafts", [])

        if not drafts:
            await update.message.reply_text(
                "No enquiry drafts are available to reject."
            )
            return

        event = load_event()

        approval_result = eventflow_app.invoke({
            "task": "process_approval",
            "customer_name": event["customer_name"],
            "approval_type": "Vendor Enquiry",
            "decision": "Rejected",
            "comments": (
                f"Customer rejected enquiry drafts for "
                f"{event['event_name']}."
            )
        })

        if approval_result.get("approval_details"):
            await update.message.reply_text(
                "Vendor enquiry drafts rejected.\n"
                "Your decision has been recorded.\n"
                "No emails or vendor messages have been sent."
            )
        else:
            await update.message.reply_text(
                "Could not record your rejection."
            )

    except Exception as error:
        print("Enquiry rejection error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't process your enquiry rejection."
        )


async def process_enquiries(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        result = send_approved_enquiries()

        if result.get("status") == "Blocked":
            await update.message.reply_text(
                "Enquiry processing blocked.\n\n"
                + result.get("message", "")
            )
            return

        message = "Vendor Enquiry Processing Results\n\n"

        for item in result.get("results", []):
            message += (
                f"Vendor ID: {item['vendor_id']}\n"
                f"Status: {item['status']}\n"
                f"Details: {item['message']}\n\n"
            )

        message += (
            "No real emails have been sent.\n"
            "Gmail integration is not configured yet."
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Enquiry processing error:", error)
        await update.message.reply_text(
            "Sorry, enquiry processing failed."
        )
