
import json
from pathlib import Path
from datetime import datetime


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_json(filename, default=None):
    path = DATA_DIR / filename

    if not path.exists():
        return default if default is not None else []

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_feedback(rating, comments, completed):

    if not 1 <= rating <= 5:
        return "Rating must be between 1 and 5."

    event = read_json("event_data.json", {})

    if not event:
        return "Event details not found."

    feedback_records = read_json("feedback.json", [])

    feedback = {
        "event_name": event.get("event_name"),
        "customer_name": event.get("customer_name"),
        "rating": rating,
        "comments": comments,
        "services_completed": completed,
        "submitted_at": datetime.now().isoformat(),
        "data_type": "DEMO"
    }

    feedback_records.append(feedback)

    with open(
        DATA_DIR / "feedback.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(feedback_records, file, indent=4)

    return "Customer feedback saved successfully."


def load_feedback():
    return read_json("feedback.json", [])


def generate_final_report():

    event = read_json("event_data.json", {})
    vendors = read_json("vendor_data.json", [])
    selections = read_json("vendor_selections.json", [])
    quotations = read_json("quotations.json", [])
    bookings = read_json("bookings.json", [])
    progress = read_json("event_progress.json", [])
    feedback = read_json("feedback.json", [])
    approvals = read_json("approvals.json", [])

    if not event:
        return {
            "status": "Failed",
            "message": "Event details not found."
        }

    report = {
        "report_type": "DEMO REPORT",
        "generated_at": datetime.now().isoformat(),
        "event_details": event,
        "vendor_database_count": len(vendors),
        "selected_vendor_records": selections,
        "quotation_records": quotations,
        "booking_records": bookings,
        "event_progress": progress,
        "customer_feedback": feedback,
        "approval_records": approvals,
        "warning": (
            "This report includes simulated data and historical "
            "records. It does not represent verified bookings, "
            "payments, vendor activity or actual expenditure."
        )
    }

    with open(
        DATA_DIR / "final_event_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    return {
        "status": "Final event report generated successfully.",
        "report": report
    }
