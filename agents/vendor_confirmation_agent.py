
from agents.booking_model import VendorConfirmation
from services.vendor_confirmation_service import (
    save_vendor_confirmation,
    get_vendor_confirmation
)


def vendor_confirmation_agent(state):

    confirmation = VendorConfirmation(
        vendor_id=state["vendor_id"],
        event_name=state["event_name"],
        event_date=state["event_date"],
        event_time=state.get("event_time"),
        service=state["service"],
        confirmed_services=state["confirmed_services"],
        agreed_price=state["agreed_price"],
        status=state.get("status", "Pending"),
        confirmation_message=state.get(
            "confirmation_message"
        )
    )

    existing = get_vendor_confirmation(
        confirmation.vendor_id
    )

    result = save_vendor_confirmation(confirmation)

    return {
        "vendor_confirmation_details": confirmation.model_dump(),
        "previous_confirmation": existing,
        "status": result
    }
