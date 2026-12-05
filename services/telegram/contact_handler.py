
from telegram import Update
from telegram.ext import ContextTypes

from services.vendor_contact_service import (
    load_vendor_contacts,
    approve_contact_sharing,
    reject_contact_sharing,
    get_shareable_vendor_contact
)


async def show_vendor_contacts(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    contacts = load_vendor_contacts()

    if not contacts:
        await update.message.reply_text(
            "No vendor contacts have been saved."
        )
        return

    message = "VENDOR CONTACT RECORDS\n\n"

    for contact in contacts:
        message += (
            f"Vendor ID: {contact['vendor_id']}\n"
            f"Vendor: {contact['vendor_name']}\n"
            f"Service: {contact['service']}\n"
            f"Verification: {contact['verification_status']}\n"
            f"Vendor Consent: "
            f"{contact['vendor_consent_to_share']}\n"
            f"Customer Approval: "
            f"{contact['customer_approval']}\n"
            f"Shared: {contact['shared_with_customer']}\n\n"
        )

    await update.message.reply_text(message)


async def approve_vendor_contact(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Usage: /approve_contact_sharing V001"
        )
        return

    vendor_id = context.args[0].upper()

    result = approve_contact_sharing(vendor_id)

    await update.message.reply_text(result)


async def reject_vendor_contact(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Usage: /reject_contact_sharing V001"
        )
        return

    vendor_id = context.args[0].upper()

    result = reject_contact_sharing(vendor_id)

    await update.message.reply_text(result)


async def share_vendor_contact(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not context.args:
        await update.message.reply_text(
            "Usage: /share_vendor_contact V001"
        )
        return

    vendor_id = context.args[0].upper()

    contact = get_shareable_vendor_contact(vendor_id)

    if not contact:
        await update.message.reply_text(
            "Contact cannot be shared.\n"
            "Required: verified contact, vendor consent, "
            "customer approval and available contact details."
        )
        return

    message = (
        "AUTHORIZED VENDOR CONTACT\n\n"
        f"Vendor: {contact['vendor_name']}\n"
        f"Service: {contact['service']}\n"
    )

    if contact.get("contact_person"):
        message += (
            f"Contact Person: {contact['contact_person']}\n"
        )

    if contact.get("phone_number"):
        message += (
            f"Phone: {contact['phone_number']}\n"
        )

    if contact.get("email"):
        message += (
            f"Email: {contact['email']}\n"
        )

    await update.message.reply_text(message)
