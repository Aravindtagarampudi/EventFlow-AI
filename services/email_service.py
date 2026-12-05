from services.vendor_service import load_vendors


def get_vendor_email(vendor_id):

    vendors = load_vendors()

    for vendor in vendors:
        if vendor["vendor_id"] == vendor_id:
            return vendor.get("email")

    return None


def send_vendor_enquiry(recipient_email, subject, message):

    if not recipient_email:
        return {
            "success": False,
            "status": "Failed",
            "message": "Vendor email address is missing."
        }

    # Gmail integration will be added later.
    # No email is sent yet.

    return {
        "success": False,
        "status": "Not Configured",
        "message": "Gmail integration is not configured yet."
    }