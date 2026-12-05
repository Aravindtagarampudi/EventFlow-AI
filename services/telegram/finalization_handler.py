
from telegram import Update
from telegram.ext import ContextTypes

from agents.finalization_agent import finalization_agent


async def submit_customer_feedback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /submit_feedback RATING COMMENTS\n\n"
            "Example: /submit_feedback 5 Excellent event"
        )
        return

    try:
        rating = int(context.args[0])
    except ValueError:
        await update.message.reply_text(
            "Rating must be a number from 1 to 5."
        )
        return

    comments = " ".join(context.args[1:])

    result = finalization_agent({
        "task": "submit_feedback",
        "rating": rating,
        "comments": comments,
        "services_completed": "Customer feedback submitted"
    })

    await update.message.reply_text(result["status"])


async def show_customer_feedback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    result = finalization_agent({
        "task": "show_feedback"
    })

    feedback = result["feedback"]

    if not feedback:
        await update.message.reply_text(
            "No customer feedback available."
        )
        return

    message = "EVENTFLOW AI - CUSTOMER FEEDBACK\n\n"

    for item in feedback:
        message += (
            f"Customer: {item['customer_name']}\n"
            f"Event: {item['event_name']}\n"
            f"Rating: {item['rating']}/5\n"
            f"Comments: {item['comments']}\n\n"
        )

    await update.message.reply_text(message)


async def show_final_report(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    result = finalization_agent({
        "task": "final_report"
    })

    if not result.get("report"):
        await update.message.reply_text(
            result.get("message", "Report generation failed.")
        )
        return

    report = result["report"]
    event = report["event_details"]

    message = (
        "EVENTFLOW AI - FINAL EVENT REPORT\n\n"
        f"Event: {event['event_name']}\n"
        f"Customer: {event['customer_name']}\n"
        f"Date: {event['event_date']}\n"
        f"Location: {event['location']}\n"
        f"Budget: Rs. {event['budget']:g}\n\n"
        f"Vendor records: {report['vendor_database_count']}\n"
        f"Booking records: {len(report['booking_records'])}\n"
        f"Progress updates: {len(report['event_progress'])}\n"
        f"Feedback records: {len(report['customer_feedback'])}\n\n"
        "Full report saved to data/final_event_report.json\n\n"
        "DEMO REPORT: Records may contain simulated or "
        "historical data. Actual expenditure and bookings "
        "are not verified."
    )

    await update.message.reply_text(message)
