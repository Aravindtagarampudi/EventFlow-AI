from pydantic import BaseModel, Field
from typing import Optional


class VendorReply(BaseModel):
    vendor_id: str

    event_name: str

    availability: Optional[bool] = None

    quoted_price: Optional[float] = Field(
        default=None,
        gt=0
    )

    services_included: Optional[str] = None

    additional_charges: Optional[str] = None

    terms_and_conditions: Optional[str] = None

    reply_message: str

    status: str = "Received"