from agents.booking_model import VendorBooking
from services.booking_service import save_booking


def booking_agent(state):
    booking = VendorBooking(
        vendor_id=state["vendor_id"],
        event_date=state["event_date"],
        service=state["service"],
        agreed_price=state["agreed_price"],
        status=state.get("booking_status", "Pending")
    )

    result = save_booking(booking)

    return {
        "booking_details": booking.model_dump(),
        "status": result
    }