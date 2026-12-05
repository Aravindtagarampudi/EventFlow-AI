
from telegram import Update
from telegram.ext import ContextTypes

from agents.scheduling_agent import scheduling_agent
from services.scheduling_service import load_schedule


async def generate_event_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    result = scheduling_agent({})

    if not result.get("schedule_details"):
        await update.message.reply_text(
            result.get("message", result["status"])
        )
        return

    schedule = result["schedule_details"]

    message = (
        "EVENTFLOW AI - EVENT SCHEDULE\n\n"
        f"Event: {schedule['event_name']}\n"
        f"Date: {schedule['event_date']}\n"
        f"Location: {schedule['location']}\n"
        f"Status: {schedule['schedule_status']}\n\n"
    )

    for index, item in enumerate(schedule["schedule"], 1):
        message += (
            f"{index}. {item['activity']}\n"
            f"Date: {item['date']}\n"
            f"Time: {item['time']}\n"
            f"Status: {item['status']}\n\n"
        )

    message += (
        "NOTE: This is a draft planning schedule. "
        "Actual vendor bookings and timings are not confirmed."
    )

    await update.message.reply_text(message)


async def show_event_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    schedule = load_schedule()

    if not schedule:
        await update.message.reply_text(
            "No schedule found. Use /generate_schedule first."
        )
        return

    message = (
        "EVENTFLOW AI - SAVED SCHEDULE\n\n"
        f"Event: {schedule['event_name']}\n"
        f"Date: {schedule['event_date']}\n"
        f"Status: {schedule['schedule_status']}\n\n"
    )

    for index, item in enumerate(schedule["schedule"], 1):
        message += (
            f"{index}. {item['activity']}\n"
            f"Date: {item['date']}\n"
            f"Status: {item['status']}\n\n"
        )

    await update.message.reply_text(message)
