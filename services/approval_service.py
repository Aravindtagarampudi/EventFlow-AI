import json
from pathlib import Path
from agents.approval_model import CustomerApproval

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "approvals.json"


def save_approval(approval: CustomerApproval):
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            approvals = json.load(file)
    else:
        approvals = []

    approvals.append(approval.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(approvals, file, indent=4)

    return "Customer approval saved successfully!"


def load_approvals():
    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)