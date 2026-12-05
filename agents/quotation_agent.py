
from agents.booking_model import VendorQuotation
from services.quotation_service import save_quotation


def quotation_agent(state):
    quotation = VendorQuotation(
        vendor_id=state["vendor_id"],
        quoted_price=state["quoted_price"],
        availability=state["availability"],
        terms=state.get("terms")
    )

    result = save_quotation(quotation)

    return {
        "quotation_details": quotation.model_dump(),
        "status": result
    }


def negotiate_quotation(state):
    quoted_price = state["quoted_price"]
    target_price = state["target_price"]

    if target_price <= 0 or quoted_price <= 0:
        return {
            "status": "Invalid quotation or target price"
        }

    if target_price >= quoted_price:
        return {
            "status": "Target price must be lower than quoted price"
        }

    return {
        "vendor_id": state["vendor_id"],
        "original_price": quoted_price,
        "target_price": target_price,
        "requested_discount": quoted_price - target_price,
        "discount_percentage": round(
            ((quoted_price - target_price) / quoted_price) * 100,
            2
        ),
        "negotiation_message": (
            f"Hello, thank you for your quotation of "
            f"Rs. {quoted_price:,.2f}. Our target budget is "
            f"Rs. {target_price:,.2f}. Could you please consider "
            f"offering your service at this price? "
            f"We look forward to your response."
        ),
        "status": "Negotiation draft prepared - customer approval required"
    }
