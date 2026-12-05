
from services.event_service import load_event
from services.vendor_selection_service import load_selections
from services.approval_service import load_approvals
from services.vendor_enquiry_service import load_enquiries
from services.vendor_service import load_vendors
from services.enquiry_approval_service import verify_enquiry_approval
from services.email_service import (
    get_vendor_email,
    send_vendor_enquiry
)
from workflows.event_workflow import eventflow_app


def normalize(value):
    return str(value).strip().casefold()


def generate_enquiry_drafts():

    event = load_event()
    selections = load_selections()
    approvals = load_approvals()
    existing_enquiries = load_enquiries()
    vendors = load_vendors()

    if not event:
        return {"status": "Event details not found", "drafts": []}

    if not selections:
        return {"status": "No vendor selections found", "drafts": []}

    required_services = {
        normalize(service)
        for service in event.get("required_services", [])
    }

    selected_services = {
        normalize(selection["service"])
        for selection in selections
    }

    missing_services = required_services - selected_services

    if missing_services:
        return {
            "status": "Missing vendor selections: "
            + ", ".join(sorted(missing_services)),
            "drafts": []
        }

    vendor_names = ", ".join(
        selection["vendor_name"] for selection in selections
    )

    accepted_comments = {
        "Customer approved selected vendors: " + vendor_names,
        "Customer approved the selected vendors: " + vendor_names
    }

    matching_approvals = [
        approval for approval in approvals
        if normalize(approval.get("customer_name", ""))
        == normalize(event["customer_name"])
        and normalize(approval.get("approval_type", ""))
        == "vendor selection"
        and approval.get("comments", "") in accepted_comments
    ]

    if not matching_approvals:
        return {
            "status": "Customer vendor approval is required",
            "drafts": []
        }

    if matching_approvals[-1].get("decision") != "Approved":
        return {
            "status": "Vendor selections are not approved",
            "drafts": []
        }

    current_drafts = {}

    for enquiry in existing_enquiries:
        if enquiry.get("event_name") == event["event_name"]:
            current_drafts[enquiry["vendor_id"]] = enquiry

    for selection in selections:

        vendor_id = selection["vendor_id"]

        if vendor_id in current_drafts:
            continue

        vendor = next(
            (
                item for item in vendors
                if item["vendor_id"] == vendor_id
            ),
            None
        )

        if not vendor:
            continue

        if normalize(vendor["service"]) != normalize(selection["service"]):
            continue

        result = eventflow_app.invoke({
            "task": "prepare_enquiry",
            "vendor": vendor,
            "event_details": event
        })

        if result.get("enquiry_details"):
            current_drafts[vendor_id] = result["enquiry_details"]

    drafts = [
        current_drafts[selection["vendor_id"]]
        for selection in selections
        if selection["vendor_id"] in current_drafts
    ]

    return {
        "status": "Enquiry draft generation completed",
        "drafts": drafts
    }


def send_approved_enquiries():

    approval = verify_enquiry_approval()

    if not approval["approved"]:
        return {
            "status": "Blocked",
            "message": approval["message"],
            "results": []
        }

    draft_result = generate_enquiry_drafts()

    if not draft_result["drafts"]:
        return {
            "status": "Blocked",
            "message": draft_result["status"],
            "results": []
        }

    vendors = load_vendors()
    results = []

    for draft in draft_result["drafts"]:

        vendor_id = draft["vendor_id"]

        vendor = next(
            (
                item for item in vendors
                if item["vendor_id"] == vendor_id
            ),
            None
        )

        if not vendor:
            results.append({
                "vendor_id": vendor_id,
                "status": "Failed",
                "message": "Vendor record not found."
            })
            continue

        if vendor.get("demo_data", False):
            results.append({
                "vendor_id": vendor_id,
                "status": "Skipped",
                "message": "Demo vendor. No email sent."
            })
            continue

        recipient_email = get_vendor_email(vendor_id)

        if not recipient_email:
            results.append({
                "vendor_id": vendor_id,
                "status": "Failed",
                "message": "Verified vendor email is missing."
            })
            continue

        result = send_vendor_enquiry(
            recipient_email=recipient_email,
            subject=f"Event Enquiry - {draft['event_name']}",
            message=draft["message"]
        )

        results.append({
            "vendor_id": vendor_id,
            "status": result["status"],
            "message": result["message"]
        })

    return {
        "status": "Enquiry processing completed",
        "message": "Enquiry results generated. Check individual vendor statuses.",
        "results": results
    }
