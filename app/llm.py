"""The only file that talks to Gemini.
Two jobs: classify feedback, and match a new complaint to existing ones."""
import json
from functools import lru_cache

from google import genai
from google.genai import types

from app import config

CATEGORIES = ["Complaint", "Compliment", "feature addition request"]

CLASSIFY_PROMPT = """Classify the user's feedback into exactly one of these categories:

Complaint
Compliment
feature addition request

Return ONLY the category name.
Do not return JSON.
Do not add explanations.

Feedback:
"""

MATCH_PROMPT = """You are a complaint matching agent.

Compare the NEW COMPLAINT with the EXISTING COMPLAINT RECORDS.
Determine whether the new complaint describes the same underlying issue as an existing record.
Do not require identical wording. Compare the meaning and the underlying problem.

Return ONLY valid JSON in this exact format:

{"existingIssue": true, "issue": "short name of the issue", "matchedRecordId": "Airtable record ID", "confidence": 0.95}

If there is no matching issue, return:

{"existingIssue": false, "issue": "short name of the new issue", "matchedRecordId": "", "confidence": 0.0}

Rules:
- existingIssue must be true or false.
- issue must be short and clear.
- matchedRecordId must be one of the record IDs listed below, or empty if no match.
- confidence must be between 0 and 1.
- Return JSON only. No explanations, no markdown.
"""

NO_MATCH = {"existingIssue": False, "issue": "", "matchedRecordId": "", "confidence": 0.0}

# this block of code(51-53) saves the key means call one time and saves it rather than asking for key everytime when a feedback is inserted.
@lru_cache(maxsize=1)# creates the connection once and reuses it.
def _client() -> genai.Client:
    return genai.Client(api_key=config.GEMINI_API_KEY)


def _generate(prompt: str, json_mode: bool = False) -> str:
    cfg = types.GenerateContentConfig(
        temperature=0,
        response_mime_type="application/json" if json_mode else None,
    )
    resp = _client().models.generate_content(
        model=config.GEMINI_MODEL, contents=prompt, config=cfg
    )
    return (resp.text or "").strip()


def classify_feedback(feedback: str) -> str:
    """Returns one of CATEGORIES, or 'Unclassified' if the model says something else."""
    raw = _generate(CLASSIFY_PROMPT + feedback).strip().strip(".\"'").lower()
    for category in CATEGORIES:          # exact match first
        if raw == category.lower():
            return category
    for category in CATEGORIES:          # then tolerate extra words
        if category.lower() in raw:
            return category
    return "Unclassified"


def match_complaint(feedback: str, existing: list[dict]) -> dict:
    """Ask Gemini whether this complaint is the same issue as an existing record."""
    if not existing:
        return dict(NO_MATCH)

    lines = []
    for rec in existing[:200]:           # keep the prompt a sensible size
        f = rec.get("fields", {})
        lines.append(f'- id: {rec["id"]} | issue: {f.get("Issue", "")} | count: {f.get("Occurrence count", 0)}')

    prompt = (
        MATCH_PROMPT
        + f"\nNEW COMPLAINT:\n{feedback}\n\nEXISTING COMPLAINT RECORDS:\n"
        + "\n".join(lines)
    )

    try:
        data = json.loads(_generate(prompt, json_mode=True))
    except (json.JSONDecodeError, ValueError):
        return dict(NO_MATCH)

    result = {
        "existingIssue": bool(data.get("existingIssue")),
        "issue": str(data.get("issue", "")),
        "matchedRecordId": str(data.get("matchedRecordId", "")),
        "confidence": float(data.get("confidence") or 0),
    }

    # Safety checks: ID must really exist, and confidence must be high enough
    valid_ids = {r["id"] for r in existing}
    if (
        result["matchedRecordId"] not in valid_ids
        or result["confidence"] < config.MATCH_MIN_CONFIDENCE
    ):
        result["existingIssue"] = False
        result["matchedRecordId"] = ""
    return result
