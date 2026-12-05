
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

from agents.supervisor_agent import supervisor_agent


class EventState(TypedDict, total=False):
    task: str
    customer_name: str
    event_type: str
    event_name: str
    event_date: str
    event_time: str
    service: str
    location: str
    guest_count: int
    budget: float
    preferred_style: str
    required_services: list[str]

    vendor_results: list[dict[str, Any]]
    event_details: dict[str, Any]
    vendor: dict[str, Any]
    enquiry_details: dict[str, Any]

    status: str
    vendor_id: str
    quoted_price: float
    target_price: float
    original_price: float
    requested_discount: float
    discount_percentage: float
    negotiation_message: str
    availability: bool
    terms: str

    quotation_details: dict[str, Any]
    agreed_price: float
    booking_status: str
    booking_details: dict[str, Any]
    proposal_details: dict[str, Any]

    approval_type: str
    decision: str
    comments: str
    approval_details: dict[str, Any]

    services_included: str
    additional_charges: str
    terms_and_conditions: str
    reply_message: str
    vendor_reply_details: dict[str, Any]

    confirmed_services: str
    confirmation_message: str
    vendor_confirmation_details: dict[str, Any]
    previous_confirmation: dict[str, Any]
    contact_action: str
    vendor_name: str
    contact_person: str
    phone_number: str
    email: str
    verification_status: str
    vendor_consent_to_share: bool
    customer_approval: str
    vendor_contact_details: dict[str, Any]

def run_supervisor(state: EventState):
    return supervisor_agent(state)


graph = StateGraph(EventState)

graph.add_node("supervisor", run_supervisor)

graph.set_entry_point("supervisor")

graph.add_edge("supervisor", END)

eventflow_app = graph.compile()
