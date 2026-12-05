
from services.vendor_reply_service import (
    load_vendor_replies,
    get_vendor_service
)


def compare_quotations():
    replies = load_vendor_replies()

    if not replies:
        return {
            "status": "No vendor replies available",
            "quotations_by_service": {},
            "total_available_vendors": 0
        }

    latest_replies = {}

    for reply in replies:
        vendor_id = reply["vendor_id"]
        latest_replies[vendor_id] = reply

    quotations_by_service = {}

    for reply in latest_replies.values():
        if (
            reply.get("availability") is True
            and reply.get("quoted_price") is not None
        ):
            service = get_vendor_service(reply["vendor_id"])

            quotations_by_service.setdefault(
                service, []
            ).append(reply)

    for service, quotations in quotations_by_service.items():
        quotations.sort(
            key=lambda quotation: quotation["quoted_price"]
        )

    return {
        "status": "Service-wise quotation comparison completed",
        "quotations_by_service": quotations_by_service,
        "total_available_vendors": sum(
            len(quotations)
            for quotations in quotations_by_service.values()
        )
    }
