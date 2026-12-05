
from services.approval_service import load_approvals
from services.event_service import load_event
from services.vendor_selection_service import load_selections
from services.vendor_service import load_vendors
from services.email_service import (
    get_vendor_email,
    send_vendor_enquiry
)


def verify_negotiation_approval(vendor_id, target_price):

    event = load_event()
    selections = load_selections()
    approvals = load_approvals()

    if not event:
        return {
            "approved": False,
            "message": "Event details not found."
        }

    selected_vendor_ids = [
        selection["vendor_id"] for selection in selections
    ]

    if vendor_id not in selected_vendor_ids:
        return {
            "approved": False,
            "message": "Vendor has not been selected by the customer."
        }

    expected_comments = (
        f"Customer approved negotiation for "
        f"{event['event_name']}. Vendor ID: "
        f"{vendor_id}. Target price: {target_price}"
    )

    matching_approvals = [
        approval for approval in approvals
        if approval["customer_name"] == event["customer_name"]
        and approval["approval_type"] == "Vendor Negotiation"
        and approval.get("comments", "") == expected_comments
    ]

    if not matching_approvals:
        return {
            "approved": False,
            "message": "Matching customer negotiation approval not found."
        }

    latest_approval = matching_approvals[-1]

    if latest_approval["decision"] != "Approved":
        return {
            "approved": False,
            "message": "Customer has not approved this negotiation."
        }

    return {
        "approved": True,
        "message": "Customer negotiation approval verified.",
        "vendor_id": vendor_id,
        "target_price": target_price
    }


def send_approved_negotiation(
    vendor_id,
    target_price,
    negotiation_message
):

    approval = verify_negotiation_approval(
        vendor_id,
        target_price
    )

    if not approval["approved"]:
        return {
            "success": False,
            "status": "Blocked",
            "message": approval["message"]
        }

    vendors = load_vendors()

    vendor = next(
        (
            item for item in vendors
            if item["vendor_id"] == vendor_id
        ),
        None
    )

    if not vendor:
        return {
            "success": False,
            "status": "Failed",
            "message": "Vendor record not found."
        }

    if vendor.get("demo_data") is True:
        return {
            "success": False,
            "status": "Demo Vendor",
            "message": (
                "Negotiation was approved, but this is a demo vendor. "
                "No real message was sent."
            )
        }

    recipient_email = get_vendor_email(vendor_id)

    return send_vendor_enquiry(
        recipient_email,
        "EventFlow AI - Quotation Negotiation",
        negotiation_message
    )
