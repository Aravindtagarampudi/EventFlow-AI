
from services.event_service import load_event
from services.quotation_comparison_service import compare_quotations
from services.vendor_selection_service import load_selections
from services.vendor_service import load_vendors


def generate_proposal():

    event = load_event()

    if not event:
        return {
            "status": "Cannot generate proposal: Event details not found."
        }

    selected_vendors = load_selections()

    if not selected_vendors:
        return {
            "status": "Cannot generate proposal: No vendors selected."
        }

    comparison = compare_quotations()

    quotations_by_service = comparison.get(
        "quotations_by_service", {}
    )

    if not quotations_by_service:
        return {
            "status": "Cannot generate proposal without available quotations."
        }

    selected_vendor_ids = {
        vendor["vendor_id"]
        for vendor in selected_vendors
    }

    all_vendors = load_vendors()

    vendor_lookup = {
        vendor["vendor_id"]: vendor
        for vendor in all_vendors
    }

    proposal_quotations = []

    for service, quotations in quotations_by_service.items():

        for quotation in quotations:

            vendor_id = quotation["vendor_id"]

            if vendor_id not in selected_vendor_ids:
                continue

            vendor = vendor_lookup.get(vendor_id, {})

            proposal_quotations.append({
                **quotation,
                "service": service,
                "vendor_name": vendor.get(
                    "name", "Unknown Vendor"
                ),
                "demo_data": vendor.get(
                    "demo_data", False
                )
            })

    if not proposal_quotations:
        return {
            "status": "No quotations found for selected vendors."
        }

    total_cost = sum(
        quotation["quoted_price"]
        for quotation in proposal_quotations
    )

    budget = event["budget"]

    remaining_budget = budget - total_cost

    contains_demo_data = any(
        quotation["demo_data"]
        for quotation in proposal_quotations
    )

    proposal = {
        "event_details": event,
        "vendor_quotations": proposal_quotations,
        "total_estimated_cost": total_cost,
        "event_budget": budget,
        "remaining_budget": remaining_budget,
        "within_budget": total_cost <= budget,
        "budget_status": (
            "Within Budget"
            if total_cost <= budget
            else "Over Budget"
        ),
        "over_budget_amount": max(0, total_cost - budget),
        "contains_demo_data": contains_demo_data,
        "proposal_warning": (
            "DEMO PROPOSAL: Some or all vendor information "
            "and quotations are simulated. They are not real "
            "vendor offers or confirmed bookings."
            if contains_demo_data
            else "Vendor quotations are based on available records. "
                 "Final confirmation is still required."
        )
    }

    return {
        "status": "Proposal generated successfully",
        **proposal
    }
