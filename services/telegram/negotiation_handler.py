from telegram import Update
from telegram.ext import ContextTypes

from workflows.event_workflow import eventflow_app
from services.event_service import load_event
from services.telegram.quotation_handler import get_vendor_quotation
from services.negotiation_approval_service import (
    send_approved_negotiation
)


async def negotiate_vendor(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        if len(context.args) != 2:
            await update.message.reply_text(
                "Usage: /negotiate V002 35000"
            )
            return

        vendor_id = context.args[0].upper()
        target_price = float(context.args[1])

        quotation = get_vendor_quotation(vendor_id)

        if not quotation:
            await update.message.reply_text(
                "No available quotation found for this vendor."
            )
            return

        result = eventflow_app.invoke({
            "task": "negotiate_quotation",
            "vendor_id": vendor_id,
            "quoted_price": quotation["quoted_price"],
            "target_price": target_price
        })

        if not result.get("negotiation_message"):
            await update.message.reply_text(
                result.get("status", "Negotiation draft could not be created.")
            )
            return

        await update.message.reply_text(
            "NEGOTIATION DRAFT\n\n"
            f"Vendor: {vendor_id}\n"
            f"Original quotation: ₹{quotation['quoted_price']:,.2f}\n"
            f"Target price: ₹{target_price:,.2f}\n"
            f"Requested discount: ₹{result['requested_discount']:,.2f}\n\n"
            f"{result['negotiation_message']}\n\n"
            "No message has been sent.\n"
            "To approve this exact negotiation, send:\n"
            f"/approve_negotiation {vendor_id} {target_price:g}"
        )

    except ValueError:
        await update.message.reply_text(
            "Please enter a valid target price.\n"
            "Example: /negotiate V002 35000"
        )
    except Exception as error:
        print("Negotiation draft error:", error)
        await update.message.reply_text(
            "Could not generate the negotiation draft."
        )


async def approve_negotiation(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        if len(context.args) != 2:
            await update.message.reply_text(
                "Usage: /approve_negotiation V002 35000"
            )
            return

        vendor_id = context.args[0].upper()
        target_price = float(context.args[1])

        event = load_event()

        if not event:
            await update.message.reply_text(
                "Event details not found."
            )
            return

        quotation = get_vendor_quotation(vendor_id)

        if not quotation:
            await update.message.reply_text(
                "No available quotation found for this vendor."
            )
            return

        draft = eventflow_app.invoke({
            "task": "negotiate_quotation",
            "vendor_id": vendor_id,
            "quoted_price": quotation["quoted_price"],
            "target_price": target_price
        })

        if not draft.get("negotiation_message"):
            await update.message.reply_text(
                draft.get("status", "Negotiation draft could not be created.")
            )
            return

        expected_comments = (
            f"Customer approved negotiation for "
            f"{event['event_name']}. Vendor ID: "
            f"{vendor_id}. Target price: {target_price:g}"
        )

        approval_result = eventflow_app.invoke({
            "task": "process_approval",
            "customer_name": event["customer_name"],
            "approval_type": "Vendor Negotiation",
            "decision": "Approved",
            "comments": expected_comments
        })

        if approval_result.get("approval_details"):
            await update.message.reply_text(
                "Negotiation approval recorded successfully! 🎉\n\n"
                f"Vendor: {vendor_id}\n"
                f"Target price: ₹{target_price:,.2f}\n\n"
                "No message has been sent yet.\n"
                f"Use /send_negotiation {vendor_id} {target_price:g} "
                "to continue."
            )
        else:
            await update.message.reply_text(
                "Negotiation approval could not be recorded."
            )

    except ValueError:
        await update.message.reply_text(
            "Please enter a valid target price."
        )
    except Exception as error:
        print("Negotiation approval error:", error)
        await update.message.reply_text(
            "Could not record negotiation approval."
        )


async def send_negotiation(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        if len(context.args) != 2:
            await update.message.reply_text(
                "Usage: /send_negotiation V002 35000"
            )
            return

        vendor_id = context.args[0].upper()
        target_price = float(context.args[1])

        quotation = get_vendor_quotation(vendor_id)

        if not quotation:
            await update.message.reply_text(
                "No available quotation found for this vendor."
            )
            return

        draft = eventflow_app.invoke({
            "task": "negotiate_quotation",
            "vendor_id": vendor_id,
            "quoted_price": quotation["quoted_price"],
            "target_price": target_price
        })

        message = draft.get("negotiation_message")

        if not message:
            await update.message.reply_text(
                draft.get("status", "Negotiation draft could not be created.")
            )
            return

        result = send_approved_negotiation(
            vendor_id,
            target_price,
            message
        )

        await update.message.reply_text(
            f"Negotiation status: {result.get('status')}\n\n"
            f"{result.get('message')}"
        )

    except ValueError:
        await update.message.reply_text(
            "Please enter a valid target price."
        )
    except Exception as error:
        print("Negotiation processing error:", error)
        await update.message.reply_text(
            "Could not process the negotiation."
        )

