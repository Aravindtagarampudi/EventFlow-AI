
from agents.booking_model import VendorContact

from services.vendor_contact_service import (
    save_vendor_contact,
    get_vendor_contact,
    approve_contact_sharing
)


def vendor_contact_agent(state):

    action = state.get("contact_action", "")

    if action == "save_contact":

        contact = VendorContact(
            vendor_id=state["vendor_id"],
            vendor_name=state["vendor_name"],
            service=state["service"],
            contact_person=state.get("contact_person"),
            phone_number=state.get("phone_number"),
            email=state.get("email"),
            verification_status=state.get(
                "verification_status", "Unverified"
            ),
            vendor_consent_to_share=state.get(
                "vendor_consent_to_share", False
            ),
            customer_approval=state.get(
                "customer_approval", "Pending"
            ),
            shared_with_customer=False
        )

        result = save_vendor_contact(contact)

        return {
            "vendor_contact_details": contact.model_dump(),
            "status": result
        }

    elif action == "approve_sharing":

        result = approve_contact_sharing(
            state["vendor_id"]
        )

        return {
            "vendor_contact_details": get_vendor_contact(
                state["vendor_id"]
            ),
            "status": result
        }

    return {
        "status": "Unknown vendor contact action"
    }
