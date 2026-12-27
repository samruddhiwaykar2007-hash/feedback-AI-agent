"""The only file that sends Slack messages and emails."""
import smtplib
from email.message import EmailMessage

import requests

from app import config

EMAILS = {
    "Complaint": (
        "We have taken your complaint into notice",
        "Hey {name}!\n\nWe have taken your feedback and will definitely work on it. "
        "Thank you for giving your valuable time to share it.\n\nRegards,\nFeedback Team",
    ),
    "Compliment": (
        "Thank you for your feedback",
        "Hey {name}!\n\nThank you for your positive feedback. "
        "It encourages us to be more productive in this field.\n\nRegards,\nFeedback Team",
    ),
    "feature addition request": (
        "Your request is under consideration",
        "Hey {name}!\n\nThank you for your feedback. We have considered your request "
        "and will update it in our system for further review.\n\nRegards,\nFeedback Team",
    ),
}


def _slack(channel: str, text: str) -> None:
    r = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={"Authorization": f"Bearer {config.SLACK_BOT_TOKEN}"},
        json={"channel": channel, "text": text},
        timeout=15,
    )
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Slack error: {data.get('error')}")


def slack_complaint(name: str, email: str, feedback: str, count: int, high_attention: bool) -> None:
    text = f"{name}\n\n{email}\n\n{feedback}"
    if high_attention:
        text += f"\n\nNeeds high attention! This issue has now been reported {count} times."
    _slack(config.SLACK_CHANNEL_COMPLAINT, text)


def slack_feature_request(name: str, email: str, feedback: str) -> None:
    _slack(config.SLACK_CHANNEL_FEATURE, f"{name}\n\n{email}\n\n{feedback}")


def send_ack_email(category: str, name: str, to_email: str) -> None:
    subject, body = EMAILS[category]
    msg = EmailMessage()
    msg["From"] = config.GMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body.format(name=name))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
        server.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        server.send_message(msg)
