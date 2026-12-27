"""The only file that talks to Airtable (your database)."""
from datetime import datetime, timezone

import requests

from app import config

BASE_URL = f"https://api.airtable.com/v0/{config.AIRTABLE_BASE_ID}"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {config.AIRTABLE_TOKEN}",
        "Content-Type": "application/json",
    }


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---- generic helpers ----
# sending data to airtable
def _create(table: str, fields: dict) -> dict:
    r = requests.post(f"{BASE_URL}/{table}", headers=_headers(), json={"fields": fields}, timeout=20)
    r.raise_for_status()
    return r.json()

#fetching records from airtable
def _list(table: str) -> list[dict]:
    records, offset = [], None
    while True:
        params = {"offset": offset} if offset else {}
        r = requests.get(f"{BASE_URL}/{table}", headers=_headers(), params=params, timeout=20)
        r.raise_for_status()
        data = r.json() # data converted into python dictionary
        #json file contains two key-value pair,one of record:[] and other of offset.
        # .get(key whose value we want,what should be return if key doesn't exist)
        records += data.get("records", [])
        offset = data.get("offset") 
        # offset is a pointer which points to the next record.                                                                      
        if not offset:
            return records


def _update(table: str, record_id: str, fields: dict) -> dict:
    #patch function helps to update a particular field rather than updating entire record.
    r = requests.patch(f"{BASE_URL}/{table}/{record_id}", headers=_headers(), json={"fields": fields}, timeout=20)
    r.raise_for_status()
    return r.json()


# ---- things the agent actually needs ----
def save_compliment(name: str, email: str, feedback: str) -> dict:
    return _create(config.TABLE_COMPLIMENT, {"Name": name, "Email": email, "feedback": feedback})


def save_feature_request(name: str, email: str, feedback: str) -> dict:
    return _create(config.TABLE_FEATURE, {"Name": name, "Email": email, "feedback": feedback})


def get_complaints() -> list[dict]:
    return _list(config.TABLE_COMPLAINT)


def create_complaint(name: str, email: str, feedback: str) -> dict:
    return _create(
        config.TABLE_COMPLAINT,
        {
            "Name": name,
            "Email": email,
            "feedback": feedback,
            "Issue": feedback,
            "Occurrence count": 1,
            "Last Reported": _now(),
        },
    )

#handles the complaint that was reported before
def increment_complaint(record: dict) -> int:
    """Adds 1 to the record's count and returns the new count."""
    current = int(record.get("fields", {}).get("Occurrence count") or 0)
    new_count = current + 1
    _update(
        config.TABLE_COMPLAINT,
        record["id"],
        {"Occurrence count": new_count, "Last Reported": _now()},
    )
    return new_count
