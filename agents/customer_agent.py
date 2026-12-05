from agents.event_model import EventRequirements
from services.event_service import save_event


def customer_agent(state):
    event = EventRequirements(**state)

    result = save_event(event)

    return {
        "event_details": event.model_dump(),
        "status": result
    }