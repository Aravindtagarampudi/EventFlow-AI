from services.vendor_service import search_vendors


def vendor_agent(state):
    service = state.get("service", "")
    location = state.get("location", "")
    budget = state.get("budget", 0)

    vendors = search_vendors(
        service=service,
        location=location,
        max_budget=budget
    )

    return {
        "vendor_results": vendors
    }