
from pydantic import BaseModel
from typing import Literal


class CustomerApproval(BaseModel):
    customer_name: str

    approval_type: Literal[
        "Vendor Enquiry",
        "Final Quotation",
        "Final Proposal",
        "Vendor Selection",
        "Vendor Negotiation",
        "Booking"
    ]

    decision: Literal[
        "Approved",
        "Rejected",
        "Pending"
    ]

    comments: str = ""
