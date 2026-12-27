"""The agent's brain: the same flow as your n8n workflow.

form -> classify -> Complaint / Compliment / Feature request -> save -> Slack -> email
"""
import logging

from app import airtable, config, llm, notifier

log = logging.getLogger("agent")

# *args tells that much statements can be inserted .
def _step(actions: list[str], label: str, fn, *args):
    #_step(actions,"email", send_email,'abc@gmail.com','we get your compliment')
    """Run a notification step. If Slack/Gmail fails, log it but keep going."""
    try:
        # send_email("abc@gmail.com",'we get your compliment')=fn(*args)
        fn(*args)
        actions.append(f"{label}: done")
    except Exception as e:  # noqa: BLE001
        log.exception("%s failed", label)
        actions.append(f"{label}: FAILED ({e})")


def _handle_complaint(name: str, email: str, feedback: str, actions: list[str]) -> int:
    existing = airtable.get_complaints()
    match = llm.match_complaint(feedback, existing)

    matched = None
    if match["existingIssue"]:
        matched = next((r for r in existing if r["id"] == match["matchedRecordId"]), None)

    if matched:
        count = airtable.increment_complaint(matched)
        actions.append(f"Matched existing issue '{match['issue']}' -> count is now {count}")
    else:
        airtable.create_complaint(name, email, feedback)
        count = 1
        actions.append("New issue -> created complaint record (count 1)")

    high = count >= config.HIGH_ATTENTION_THRESHOLD
    _step(actions, "Slack #complain", notifier.slack_complaint, name, email, feedback, count, high)
    _step(actions, "Email to user", notifier.send_ack_email, "Complaint", name, email)
    return count


def _handle_compliment(name: str, email: str, feedback: str, actions: list[str]) -> None:
    airtable.save_compliment(name, email, feedback)
    actions.append("Saved compliment")
    _step(actions, "Email to user", notifier.send_ack_email, "Compliment", name, email)


def _handle_feature_request(name: str, email: str, feedback: str, actions: list[str]) -> None:
    airtable.save_feature_request(name, email, feedback)
    actions.append("Saved feature request")
    _step(actions, "Slack #feature-addition-request", notifier.slack_feature_request, name, email, feedback)
    _step(actions, "Email to user", notifier.send_ack_email, "feature addition request", name, email)


def run_agent(name: str, email: str, feedback: str) -> dict:
    actions: list[str] = []
    category = llm.classify_feedback(feedback)
    actions.append(f"Classified as: {category}")
    count = None

    if category == "Complaint":
        count = _handle_complaint(name, email, feedback, actions)
    elif category == "Compliment":
        _handle_compliment(name, email, feedback, actions)
    elif category == "feature addition request":
        _handle_feature_request(name, email, feedback, actions)
    else:
        actions.append("Could not classify -> nothing saved or sent")

    return {"category": category, "occurrence_count": count, "actions": actions}
