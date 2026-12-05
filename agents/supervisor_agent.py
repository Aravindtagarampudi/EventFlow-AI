
from agents.vendor_agent import vendor_agent
from agents.customer_agent import customer_agent
from agents.enquiry_agent import enquiry_agent
from agents.quotation_agent import (
    quotation_agent,
    negotiate_quotation
)
from agents.booking_agent import booking_agent
from agents.proposal_agent import proposal_agent
from agents.approval_agent import approval_agent
from agents.vendor_reply_agent import vendor_reply_agent
from agents.vendor_confirmation_agent import vendor_confirmation_agent
from agents.vendor_contact_agent import vendor_contact_agent

def supervisor_agent(state):
    task = state.get("task", "")

    if task == "search_vendors":
        result = vendor_agent(state)
        return {**state, **result, "status": "Vendor search completed"}

    elif task == "collect_requirements":
        result = customer_agent(state)
        return {**state, **result}

    elif task == "prepare_enquiry":
        result = enquiry_agent(state)
        return {**state, **result}

    elif task == "process_quotation":
        result = quotation_agent(state)
        return {**state, **result}

    elif task == "negotiate_quotation":
        result = negotiate_quotation(state)
        return {**state, **result}

    elif task == "create_booking":
        result = booking_agent(state)
        return {**state, **result}

    elif task == "generate_proposal":
        result = proposal_agent(state)
        return {**state, **result}

    elif task == "process_approval":
        result = approval_agent(state)
        return {**state, **result}

    elif task == "process_vendor_reply":
        result = vendor_reply_agent(state)
        return {**state, **result}

    elif task == "process_vendor_confirmation":
        result = vendor_confirmation_agent(state)
        return {**state, **result}
    elif task == "process_vendor_contact":
        result = vendor_contact_agent(state)
        return {**state, **result}
    return {
        **state,
        "status": "Unknown task"
    }
