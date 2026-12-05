
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters
)

from config.settings import BOT_TOKEN

from services.telegram.event_handler import (
    start,
    confirm_event,
    handle_message
)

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


def create_telegram_app():

    if not BOT_TOKEN:
        raise ValueError(
            "Telegram bot token is missing. "
            "Check TELEGRAM_BOT_TOKEN in your .env file."
        )

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    handlers = [
        ("start", start),
        ("confirm", confirm_event),

        ("vendors", show_vendors),
        ("select", select_vendor),
        ("selections", show_selections),
        ("approve_vendors", approve_vendors),

        ("prepare_enquiries", prepare_enquiries),
        ("approve_enquiries", approve_enquiries),
        ("reject_enquiries", reject_enquiries),
        ("process_enquiries", process_enquiries),

        ("vendor_replies", show_vendor_replies),
        ("compare_quotations", show_quotation_comparison),

        ("proposal", show_proposal),
        ("approve_proposal", approve_proposal),

        ("negotiate", negotiate_vendor),
        ("approve_negotiation", approve_negotiation),
        ("send_negotiation", send_negotiation),

        ("vendor_confirmations", show_vendor_confirmations),
        ("record_confirmation", record_simulated_confirmation),

        ("vendor_contacts", show_vendor_contacts),
        ("approve_contact_sharing", approve_vendor_contact),
        ("reject_contact_sharing", reject_vendor_contact),
        ("share_vendor_contact", share_vendor_contact),

        ("bookings", show_bookings),
        ("approve_booking", approve_booking),
        ("book_vendor", book_vendor),

        # Step 24 - Event Scheduling
        ("generate_schedule", generate_event_schedule),
        ("schedule", show_event_schedule),

        # Step 25 - Event-day Coordination
        ("update_progress", update_event_progress),
        ("event_progress", show_event_progress),

        # Steps 26 and 27 - Feedback and Final Report
        ("submit_feedback", submit_customer_feedback),
        ("customer_feedback", show_customer_feedback),
        ("final_report", show_final_report),
    ]

    for command, callback in handlers:
        application.add_handler(
            CommandHandler(command, callback)
        )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    return application
