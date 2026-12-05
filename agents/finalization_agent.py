
from services.finalization_service import (
    save_feedback,
    load_feedback,
    generate_final_report
)


def finalization_agent(state):

    task = state.get("task")

    if task == "submit_feedback":

        result = save_feedback(
            state["rating"],
            state.get("comments", ""),
            state.get("services_completed", "Not specified")
        )

        return {"status": result}

    if task == "show_feedback":

        return {
            "status": "Feedback retrieved",
            "feedback": load_feedback()
        }

    if task == "final_report":

        return generate_final_report()

    return {
        "status": "Invalid finalization task."
    }
