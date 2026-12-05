
from pydantic import BaseModel, Field
from typing import Optional, Literal


class VendorEnquiry(BaseModel):
    vendor_id: str
    event_name: str
    service: str
    message: str
    status: str = "Draft"


class VendorQuotation(BaseModel):
    vendor_id: str
    quoted_price: float = Field(gt=0)
    availability: bool
    terms: Optional[str] = None


class VendorConfirmation(BaseModel):
    vendor_id: str
    event_name: str
    event_date: str
    event_time: Optional[str] = None
    service: str
    confirmed_services: str
    agreed_price: float = Field(gt=0)

    status: Literal[
        "Pending",
        "Confirmed",
        "Rejected"
    ] = "Pending"

    confirmation_message: Optional[str] = None


class VendorBooking(BaseModel):
    vendor_id: str
    event_date: str
    service: str
    agreed_price: float = Field(gt=0)

    status: Literal[
        "Pending",
        "Confirmed",
        "Cancelled"
    ] = "Pending"


class VendorContact(BaseModel):
    vendor_id: str
    vendor_name: str
    service: str

    contact_person: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None

    verification_status: Literal[
        "Unverified",
        "Verified",
        "Rejected"
    ] = "Unverified"

    vendor_consent_to_share: bool = False

    customer_approval: Literal[
        "Pending",
        "Approved",
        "Rejected"
    ] = "Pending"

    shared_with_customer: bool = False
