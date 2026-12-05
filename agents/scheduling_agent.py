
from services.scheduling_service import generate_schedule


def scheduling_agent(state=None):

    result = generate_schedule()

    return {
        "status": result["status"],
        "schedule_details": result.get("schedule"),
        "message": result.get("message", "")
    }
