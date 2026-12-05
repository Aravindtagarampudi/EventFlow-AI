from agents.approval_model import CustomerApproval
from services.approval_service import save_approval


def approval_agent(state):
    approval = CustomerApproval(
        customer_name=state["customer_name"],
        approval_type=state["approval_type"],
        decision=state["decision"],
        comments=state.get("comments", "")
    )

    result = save_approval(approval)

    return {
        "approval_details": approval.model_dump(),
        "status": result
    }