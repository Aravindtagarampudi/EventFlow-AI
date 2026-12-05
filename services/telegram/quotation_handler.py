
from telegram import Update
from telegram.ext import ContextTypes

from services.vendor_reply_service import load_vendor_replies
from services.quotation_comparison_service import compare_quotations
from services.proposal_service import generate_proposal
from workflows.event_workflow import eventflow_app


async def show_vendor_replies(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        replies = load_vendor_replies()

        if not replies:
            await update.message.reply_text(
                "No vendor replies received yet."
            )
            return

        message = "Vendor Reply Summary\n\n"

        for reply in replies:
            availability = reply.get("availability")

            if availability is True:
                availability_text = "Available"
            elif availability is False:
                availability_text = "Not Available"
            else:
                availability_text = "Not Specified"

            quoted_price = reply.get("quoted_price")

            if quoted_price is None:
                price_text = "Not provided"
            else:
                price_text = f"₹{quoted_price:,.2f}"

            message += (
                f"Vendor ID: {reply['vendor_id']}\n"
                f"Event: {reply['event_name']}\n"
                f"Availability: {availability_text}\n"
                f"Quoted Price: {price_text}\n"
                f"Services: {reply.get('services_included') or 'Not provided'}\n"
                f"Additional Charges: {reply.get('additional_charges') or 'Not provided'}\n"
                f"Terms: {reply.get('terms_and_conditions') or 'Not provided'}\n"
                f"Reply: {reply.get('reply_message') or 'Not provided'}\n"
                f"Status: {reply.get('status', 'Unknown')}\n"
                "------------------------\n"
            )

        message += (
            "\n⚠️ DEMO DATA NOTICE\n"
            "These saved replies include simulated test data. "
            "They are not verified real vendor responses."
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Vendor reply display error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't retrieve vendor replies."
        )


async def show_quotation_comparison(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        result = compare_quotations()

        quotations_by_service = result.get(
            "quotations_by_service", {}
        )

        if not quotations_by_service:
            await update.message.reply_text(
                result.get(
                    "status",
                    "No available vendor quotations found."
                )
            )
            return

        message = "📊 Service-wise Quotation Comparison\n\n"

        for service, quotations in quotations_by_service.items():
            message += f"🔹 {service}\n\n"

            for quotation in quotations:
                quoted_price = quotation.get("quoted_price")

                if quoted_price is None:
                    price_text = "Not provided"
                else:
                    price_text = f"₹{quoted_price:,.2f}"

                message += (
                    f"Vendor ID: {quotation['vendor_id']}\n"
                    f"Event: {quotation.get('event_name', 'Not provided')}\n"
                    f"Quoted Price: {price_text}\n"
                    f"Availability: Available\n"
                    f"Services Included: "
                    f"{quotation.get('services_included') or 'Not provided'}\n"
                    f"Additional Charges: "
                    f"{quotation.get('additional_charges') or 'Not provided'}\n"
                    f"Terms: "
                    f"{quotation.get('terms_and_conditions') or 'Not provided'}\n\n"
                )

            message += "------------------------\n\n"

        message += (
            f"Total Vendors Compared: "
            f"{result.get('total_available_vendors', 0)}\n\n"
            "⚠️ DEMO DATA NOTICE\n"
            "These are simulated vendor replies, not verified quotations.\n"
            "Additional charges may change the final cost.\n"
            "Compare vendors within the same service before deciding."
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Quotation comparison error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't compare the quotations."
        )


def get_vendor_quotation(vendor_id):
    comparison = compare_quotations()
    quotations = comparison.get("quotations_by_service", {})

    for service_quotations in quotations.values():
        for quotation in service_quotations:
            if quotation["vendor_id"] == vendor_id:
                return quotation

    return None


async def show_proposal(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        proposal = generate_proposal()

        if proposal.get("status") != "Proposal generated successfully":
            await update.message.reply_text(
                proposal.get(
                    "status",
                    "The final proposal could not be generated."
                )
            )
            return

        event = proposal["event_details"]
        quotations = proposal.get("vendor_quotations", [])

        message = (
            "📋 EVENTFLOW AI - FINAL PROPOSAL\n\n"
            f"Customer: {event['customer_name']}\n"
            f"Event: {event['event_name']}\n"
            f"Event Type: {event['event_type']}\n"
            f"Date: {event['event_date']}\n"
            f"Location: {event['location']}\n"
            f"Guests: {event['guest_count']}\n\n"
            "SELECTED VENDOR QUOTATIONS\n\n"
        )

        for quotation in quotations:
            message += (
                f"Service: {quotation.get('service', 'Not specified')}\n"
                f"Vendor: {quotation.get('vendor_name', 'Unknown')}\n"
                f"Vendor ID: {quotation['vendor_id']}\n"
                f"Quoted Price: ₹{quotation['quoted_price']:,.2f}\n"
                f"Availability: "
                f"{'Available' if quotation.get('availability') else 'Not confirmed'}\n"
                f"Services Included: "
                f"{quotation.get('services_included') or 'Not provided'}\n"
                f"Additional Charges: "
                f"{quotation.get('additional_charges') or 'Not provided'}\n"
                f"Terms: "
                f"{quotation.get('terms_and_conditions') or 'Not provided'}\n"
                "------------------------\n"
            )

        total_cost = proposal["total_estimated_cost"]
        budget = proposal["event_budget"]
        remaining = proposal["remaining_budget"]

        message += (
            "\nBUDGET SUMMARY\n\n"
            f"Event Budget: ₹{budget:,.2f}\n"
            f"Total Quoted Cost: ₹{total_cost:,.2f}\n"
        )

        if proposal["within_budget"]:
            message += (
                f"Remaining Budget: ₹{remaining:,.2f}\n"
                "Budget Status: Within Budget ✅\n"
            )
        else:
            message += (
                f"Over Budget By: ₹{proposal['over_budget_amount']:,.2f}\n"
                "Budget Status: Over Budget ⚠️\n"
            )

        message += (
            "\n"
            + proposal.get("proposal_warning", "")
            + "\n\n"
            "To approve: /approve_proposal approve\n"
            "To reject: /approve_proposal reject\n\n"
            "Proposal approval does not confirm vendor bookings."
        )

        await update.message.reply_text(message)

    except Exception as error:
        print("Proposal display error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't generate the final proposal."
        )


async def approve_proposal(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        if len(context.args) != 1:
            await update.message.reply_text(
                "Please specify your decision.\n\n"
                "To approve: /approve_proposal approve\n"
                "To reject: /approve_proposal reject"
            )
            return

        decision_input = context.args[0].lower()

        if decision_input == "approve":
            decision = "Approved"
        elif decision_input == "reject":
            decision = "Rejected"
        else:
            await update.message.reply_text(
                "Invalid decision.\n"
                "Use 'approve' or 'reject'."
            )
            return

        proposal = generate_proposal()

        if proposal.get("status") != "Proposal generated successfully":
            await update.message.reply_text(
                "Proposal approval cannot be processed.\n"
                + proposal.get("status", "Proposal unavailable.")
            )
            return

        event = proposal["event_details"]

        comments = (
            f"Customer {decision.lower()} final proposal for "
            f"{event['event_name']}. "
            f"Total estimated cost: "
            f"{proposal['total_estimated_cost']:g}. "
            f"Event budget: {proposal['event_budget']:g}."
        )

        result = eventflow_app.invoke({
            "task": "process_approval",
            "customer_name": event["customer_name"],
            "approval_type": "Final Proposal",
            "decision": decision,
            "comments": comments
        })

        if not result.get("approval_details"):
            await update.message.reply_text(
                "Could not record your proposal decision."
            )
            return

        if decision == "Approved":
            message = (
                "🎉 FINAL PROPOSAL APPROVED!\n\n"
                "Your approval has been saved successfully.\n"
                f"Event: {event['event_name']}\n"
                f"Estimated Total: "
                f"₹{proposal['total_estimated_cost']:,.2f}\n\n"
            )

            if not proposal["within_budget"]:
                message += (
                    "⚠️ Your approved proposal is over budget by "
                    f"₹{proposal['over_budget_amount']:,.2f}.\n\n"
                )

            message += (
                "This is proposal approval only.\n"
                "No vendor booking or payment has been made.\n\n"
                "Final booking requires separate customer approval."
            )

        else:
            message = (
                "Proposal rejected.\n\n"
                "Your decision has been recorded successfully.\n"
                "No vendor bookings or payments have been made."
            )

        await update.message.reply_text(message)

    except Exception as error:
        print("Proposal approval error:", error)
        await update.message.reply_text(
            "Sorry, I couldn't record your proposal decision."
        )
