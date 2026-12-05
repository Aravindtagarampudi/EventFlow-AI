
from telegram import Update
from telegram.ext import ContextTypes

from agents.event_coordination_agent import (
    event_coordination_agent
)


async def update_event_progress(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /update_progress Service Status\n\n"
            "Example: /update_progress Venue Completed"
        )
        return

    service = context.args[0]
    status = " ".join(context.args[1:])

    result = event_coordination_agent({
        "task": "update",
        "service": service,
        "status": status
    })

    await update.message.reply_text(
        result["status"]
    )


async def show_event_progress(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    result = event_coordination_agent({})

    progress = result["progress"]

    if not progress:
        await update.message.reply_text(
            "No event progress updates recorded yet."
        )
        return

    message = "EVENTFLOW AI - EVENT DAY PROGRESS\n\n"

    for item in progress:
        message += (
            f"Service: {item['service']}\n"
            f"Status: {item['status']}\n"
            f"Notes: {item['notes']}\n\n"
        )

    message += (
        "Note: Progress reflects manually recorded updates. "
        "It is not independently verified."
    )

    await update.message.reply_text(message)
