
from agents.booking_model import VendorEnquiry
from services.vendor_enquiry_service import save_enquiry


def enquiry_agent(state):
    vendor = state.get("vendor", {})
    event = state.get("event_details", {})

    if not vendor or not event:
        return {
            "status": "Missing vendor or event details",
            "enquiry_details": {}
        }

    enquiry = VendorEnquiry(
        vendor_id=vendor["vendor_id"],
        event_name=event["event_name"],
        service=vendor["service"],
        message=(
            f"Hello {vendor['name']},\n\n"
            f"We are planning {event['event_name']} "
            f"on {event['event_date']} in {event['location']} "
            f"for {event['guest_count']} guests.\n\n"
            f"We are interested in your {vendor['service']} service. "
            "Please confirm your availability for the event date "
            "and provide your quotation, including all applicable "
            "charges and terms.\n\n"
            "Thank you,\n"
            f"{event['customer_name']}"
        ),
        status="Draft"
    )

    result = save_enquiry(enquiry)

    return {
        "enquiry_details": enquiry.model_dump(),
        "status": result
    }
