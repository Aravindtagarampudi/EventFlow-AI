
from services.event_coordination_service import (
    update_progress,
    get_event_progress
)


def event_coordination_agent(state):

    if state.get("task") == "update":

        result = update_progress(
            state["service"],
            state["status"],
            state.get("notes", "")
        )

        return {
            "status": result
        }

    return {
        "status": "Event progress retrieved",
        "progress": get_event_progress()
    }
