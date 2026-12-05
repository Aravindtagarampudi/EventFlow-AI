
from services.approval_service import load_approvals
from services.event_service import load_event
from services.vendor_selection_service import load_selections


def normalize(value):
    return str(value).strip().casefold()


def verify_enquiry_approval():

    event = load_event()
    selections = load_selections()
    approvals = load_approvals()

    if not event:
        return {
            "approved": False,
            "message": "Event details not found."
        }

    if not selections:
        return {
            "approved": False,
            "message": "No vendor selections found."
        }

    vendor_ids = sorted(
        str(selection["vendor_id"]).strip()
        for selection in selections
    )

    matching_approvals = [
        approval for approval in approvals
        if normalize(approval.get("customer_name")) ==
           normalize(event.get("customer_name"))
        and normalize(approval.get("approval_type")) ==
           "vendor enquiry"
    ]

    if not matching_approvals:
        return {
            "approved": False,
            "message": "Customer enquiry approval not found."
        }

    latest_approval = matching_approvals[-1]

    if normalize(latest_approval.get("decision")) != "approved":
        return {
            "approved": False,
            "message": "Vendor enquiries are not approved."
        }

    comments = latest_approval.get("comments", "")

    if not normalize(comments).startswith(
        "customer approved enquiry drafts for "
    ):
        return {
            "approved": False,
            "message": "Enquiry approval details could not be verified."
        }

    marker = "vendor ids:"
    marker_position = normalize(comments).find(marker)

    if marker_position == -1:
        return {
            "approved": False,
            "message": "Approved vendor IDs could not be verified."
        }

    approved_ids_text = comments[
        marker_position + len(marker):
    ]

    approved_vendor_ids = sorted(
        item.strip()
        for item in approved_ids_text.split(",")
        if item.strip()
    )

    if approved_vendor_ids != vendor_ids:
        return {
            "approved": False,
            "message": "Approved vendors do not match current selections."
        }

    return {
        "approved": True,
        "message": "Customer enquiry approval verified.",
        "vendor_ids": vendor_ids
    }
