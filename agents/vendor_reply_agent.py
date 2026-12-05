from agents.vendor_reply_model import VendorReply
from services.vendor_reply_service import save_vendor_reply


def vendor_reply_agent(state):

    reply = VendorReply(
        vendor_id=state["vendor_id"],
        event_name=state["event_name"],
        availability=state.get("availability"),
        quoted_price=state.get("quoted_price"),
        services_included=state.get("services_included"),
        additional_charges=state.get("additional_charges"),
        terms_and_conditions=state.get("terms_and_conditions"),
        reply_message=state["reply_message"],
        status="Received"
    )

    result = save_vendor_reply(reply)

    return {
        "vendor_reply_details": reply.model_dump(),
        "status": result
    }
