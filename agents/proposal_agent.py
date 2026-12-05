
from services.proposal_service import generate_proposal


def proposal_agent(state):

    proposal = generate_proposal()

    return {
        "proposal_details": proposal,
        "status": proposal.get(
            "status",
            "Proposal processing completed."
        )
    }
