
import re

from telegram import Update
from telegram.ext import ContextTypes

from config.llm_config import llm
from workflows.event_workflow import eventflow_app
from agents.event_model import EventRequirements, EventDraft

from services.telegram.vendor_handler import (
    show_vendors,
    show_selections,
    select_vendor,
    approve_vendors
)

from services.telegram.enquiry_handler import (
    prepare_enquiries,
    approve_enquiries,
    reject_enquiries,
    process_enquiries
)

from services.telegram.quotation_handler import (
    show_vendor_replies,
    show_quotation_comparison,
    show_proposal,
    approve_proposal
)

from services.telegram.negotiation_handler import (
    negotiate_vendor,
    approve_negotiation,
    send_negotiation
)

from services.telegram.confirmation_handler import (
    show_vendor_confirmations,
    record_simulated_confirmation
)

from services.telegram.contact_handler import (
    show_vendor_contacts,
    approve_vendor_contact,
    reject_vendor_contact,
    share_vendor_contact
)

from services.telegram.booking_handler import (
    show_bookings,
    approve_booking,
    book_vendor
)

from services.telegram.scheduling_handler import (
    generate_event_schedule,
    show_event_schedule
)

from services.telegram.coordination_handler import (
    update_event_progress,
    show_event_progress
)

from services.telegram.finalization_handler import (
    submit_customer_feedback,
    show_customer_feedback,
    show_final_report
)


async def extract_event_details(context):

    history = context.user_data.get(
        "conversation_history", []
    )

    customer_messages = [
        message
        for role, message in history
        if role == "human"
    ]

    extraction_prompt = (
        "Extract event details using only the customer's messages. "
        "Do not guess or invent missing values. "
        "Return None for missing fields. "
        "For required_services, return a list of services "
        "explicitly requested by the customer.\n\n"
        f"Customer messages: {customer_messages}"
    )

    extractor = llm.with_structured_output(EventDraft)

    return await extractor.ainvoke(extraction_prompt)


async def route_natural_language(update, context, message):

    text = message.lower().strip()

    async def call(handler, args=None):
        context.args = args or []
        await handler(update, context)
        return True

    # Event details confirmation
    if context.user_data.get("pending_event") and text in [
        "yes",
        "confirm",
        "confirm details",
        "save event",
        "save these details"
    ]:
        await confirm_event(update, context)
        return True

    # Vendor discovery
    if any(word in text for word in [
        "show vendors",
        "find vendors",
        "available vendors",
        "vendor recommendations",
        "search vendors"
    ]):
        return await call(show_vendors)

    # Vendor selections
    if any(word in text for word in [
        "show my selections",
        "my selected vendors",
        "show selections",
        "view selections"
    ]):
        return await call(show_selections)

    match = re.search(
        r"(?:select|choose|pick)\s+(v\d+)",
        text
    )

    if match:
        return await call(
            select_vendor,
            [match.group(1).upper()]
        )

    if "approve vendor" in text or "approve my selections" in text:
        return await call(approve_vendors)

    # Enquiry workflow
    if any(word in text for word in [
        "prepare enquiries",
        "prepare inquiries",
        "draft enquiries",
        "draft inquiries"
    ]):
        return await call(prepare_enquiries)

    if "approve" in text and ("enquiry" in text or "inquiry" in text):
        return await call(approve_enquiries)

    if "reject" in text and ("enquiry" in text or "inquiry" in text):
        return await call(reject_enquiries)

    if any(word in text for word in [
        "process enquiries",
        "send approved enquiries",
        "process inquiries"
    ]):
        return await call(process_enquiries)

    # Vendor replies and quotations
    if any(word in text for word in [
        "vendor replies",
        "show replies",
        "view replies"
    ]):
        return await call(show_vendor_replies)

    if any(word in text for word in [
        "compare quotations",
        "compare quotes",
        "quotation comparison",
        "show quotations"
    ]):
        return await call(show_quotation_comparison)

    if any(word in text for word in [
        "show proposal",
        "generate proposal",
        "final proposal",
        "view proposal"
    ]):
        return await call(show_proposal)

    if "approve proposal" in text:
        return await call(approve_proposal, ["approve"])

    if "reject proposal" in text:
        return await call(approve_proposal, ["reject"])

    # Negotiation
    if "approve negotiation" in text:
        return await call(approve_negotiation)

    if "send negotiation" in text:
        return await call(send_negotiation)

    if "negotiate" in text or "request discount" in text:
        return await call(negotiate_vendor)

    # Vendor confirmations
    if any(word in text for word in [
        "vendor confirmations",
        "show confirmations",
        "view confirmations"
    ]):
        return await call(show_vendor_confirmations)

    if "record confirmation" in text:
        return await call(record_simulated_confirmation)

    # Vendor contacts
    if any(word in text for word in [
        "show vendor contacts",
        "view vendor contacts",
        "vendor contact details"
    ]):
        return await call(show_vendor_contacts)

    if "approve contact sharing" in text:
        return await call(approve_vendor_contact)

    if "reject contact sharing" in text:
        return await call(reject_vendor_contact)

    if "share vendor contact" in text:
        return await call(share_vendor_contact)

    # Booking
    if any(word in text for word in [
        "show bookings",
        "my bookings",
        "view bookings"
    ]):
        return await call(show_bookings)

    if "approve booking" in text:
        return await call(approve_booking)

    if "book vendor" in text or "create booking" in text:
        return await call(book_vendor)

    # Scheduling
    if any(word in text for word in [
        "create schedule",
        "generate schedule",
        "plan event schedule"
    ]):
        return await call(generate_event_schedule)

    if any(word in text for word in [
        "show schedule",
        "view schedule",
        "my schedule"
    ]):
        return await call(show_event_schedule)

    # Event progress
    if any(word in text for word in [
        "show event progress",
        "view event progress",
        "check event progress"
    ]):
        return await call(show_event_progress)

    match = re.search(
        r"(?:update progress|mark)\s+(.+?)\s+"
        r"(not started|vendor arrived|in progress|completed|delayed)$",
        text
    )

    if match:
        service = match.group(1).strip().title()
        status = match.group(2).title()

        return await call(
            update_event_progress,
            [service, status]
        )

    # Customer feedback
    if any(word in text for word in [
        "show feedback",
        "view feedback",
        "my feedback"
    ]):
        return await call(show_customer_feedback)

    if "submit feedback" in text or "give feedback" in text:
        rating_match = re.search(
            r"\b([1-5])\b",
            text
        )

        if rating_match:
            rating = rating_match.group(1)
            comments = re.sub(
                r"submit feedback|give feedback|my rating is|rating",
                "",
                text
            )
            comments = re.sub(
                r"\b[1-5]\b",
                "",
                comments
            ).strip(" :,-")

            if comments:
                return await call(
                    submit_customer_feedback,
                    [rating, comments]
                )

        await update.message.reply_text(
            "I'd be happy to collect your feedback!\n\n"
            "Please tell me your rating from 1 to 5 "
            "and your comments.\n\n"
            "Example: My rating is 5. Excellent service."
        )
        return True

    # Final report
    if any(word in text for word in [
        "final report",
        "generate report",
        "event report",
        "show final report"
    ]):
        return await call(show_final_report)

    return False


async def confirm_event(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    event = context.user_data.get("pending_event")

    if not event:
        await update.message.reply_text(
            "There is no event waiting for confirmation. "
            "Please provide your event details first."
        )
        return

    try:
        validated_event = EventRequirements(**event)

        eventflow_app.invoke({
            "task": "collect_requirements",
            **validated_event.model_dump()
        })

        context.user_data.pop("pending_event", None)

        await update.message.reply_text(
            "Your event details have been saved successfully!\n\n"
            "You can now ask me to show available vendors."
        )

    except Exception as error:
        print("Event confirmation error:", error)

        await update.message.reply_text(
            "Sorry, I couldn't save your event details. "
            "Please check the information and try again."
        )


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data["conversation_history"] = []
    context.user_data.pop("pending_event", None)

    welcome_message = (
        "Welcome to EventFlow AI!\n\n"
        "I am your AI-powered event planning assistant.\n\n"
        "You can talk to me naturally. For example:\n\n"
        "• I want to plan a birthday party\n"
        "• Show available vendors\n"
        "• Compare quotations\n"
        "• Prepare vendor enquiries\n"
        "• Show my bookings\n"
        "• Create an event schedule\n"
        "• Show event progress\n"
        "• Submit my feedback\n"
        "• Generate my final report\n\n"
        "Let's plan your event together!"
    )

    await update.message.reply_text(welcome_message)


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    customer_message = update.message.text

    try:
        routed = await route_natural_language(
            update,
            context,
            customer_message
        )

        if routed:
            return

        history = context.user_data.setdefault(
            "conversation_history", []
        )

        history.append(("human", customer_message))

        draft = await extract_event_details(context)
        event_data = draft.model_dump()

        missing_fields = [
            field
            for field, value in event_data.items()
            if value is None
            or value == ""
            or (field == "required_services" and not value)
        ]

        if not missing_fields:

            validated_event = EventRequirements(**event_data)

            context.user_data["pending_event"] = (
                validated_event.model_dump()
            )

            event = validated_event

            summary = (
                "Please review your event details:\n\n"
                f"Customer: {event.customer_name}\n"
                f"Event type: {event.event_type}\n"
                f"Event name: {event.event_name}\n"
                f"Date: {event.event_date}\n"
                f"Location: {event.location}\n"
                f"Guests: {event.guest_count}\n"
                f"Budget: Rs. {event.budget:,.2f}\n"
                f"Theme: {event.preferred_style}\n"
                f"Services: {', '.join(event.required_services)}\n\n"
                "If everything is correct, reply: Confirm details.\n"
                "If anything is incorrect, send the corrected information."
            )

            await update.message.reply_text(summary)
            return

        system_message = (
            "You are EventFlow AI, a helpful event planning assistant. "
            "Collect these event requirements: customer name, event type, "
            "event name, event date, location, guest count, budget, "
            "preferred style and required services. "
            "Ask clear questions about information that is still missing. "
            "Do not ask again for information already provided. "
            "Never guess or invent details. "
            "Do not claim that event details have been saved."
        )

        response = await llm.ainvoke(
            [("system", system_message)] + history
        )

        ai_message = response.content
        history.append(("assistant", ai_message))

        if len(history) > 20:
            del history[:-20]

        await update.message.reply_text(ai_message)

    except Exception as error:
        print("Message handling error:", error)

        await update.message.reply_text(
            "Sorry, I couldn't process your message. "
            "Please try again."
        )
