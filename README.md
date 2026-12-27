# Customer Feedback Agent

An AI agent that does more than collect feedback. It reads each message, decides what kind of feedback it is, recognises repeated complaints, updates Airtable, alerts the team on Slack and emails the user. It is built with FastAPI and Google Gemini.

## What the Agent Does

- **Understands** each message and classifies it as a complaint, compliment or feature request
- **Matches repeated complaints** by meaning, even when the wording differs
- **Counts occurrences**, so the team can see how often an issue is reported
- **Stores** feedback in the Airtable table for its category
- **Alerts the team** on Slack about complaints and feature requests
- **Emails the user** who submitted the feedback

## Tech Stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| AI | Google Gemini API |
| Storage | Airtable |
| Notifications | Slack API, Gmail SMTP |
| Frontend | HTML |
| Containerization | Docker |

## Agent Workflow

```mermaid
flowchart TD
    A[User submits the form] --> B[FastAPI validates the input]
    B --> C{Gemini classifies the feedback}
    C -->|Complaint| D{Same issue already recorded?}
    D -->|Yes| E[Increase occurrence count]
    D -->|No| F[Create complaint record, count 1]
    E --> G[Alert complaint channel on Slack]
    F --> G
    C -->|Feature request| H[Save to feature table]
    H --> I[Alert feature channel on Slack]
    C -->|Compliment| J[Save to compliment table]
    G --> K[Email the user]
    I --> K
    J --> K
    K --> L[Return category and actions taken]
```

1. **Input:** the user submits their name, email and feedback.
2. **Classification:** Gemini decides the category.
3. **Duplicate check:** for complaints, Gemini compares the message with existing records. For example, "my phone is continuously hanging while using your app" matches "my phone hangs while using your app".
4. **Record:** Airtable is updated.
5. **Notify:** the team is alerted on Slack and the user receives an email.
6. **Report:** the API returns what was done.

Example response for a repeated complaint:

```json
{
  "category": "Complaint",
  "occurrence_count": 2,
  "actions": [
    "Classified as: Complaint",
    "Matched existing issue 'my phone hangs while using your app' -> count is now 2",
    "Slack #complain: done",
    "Email to user: done"
  ]
}
```

## Project Structure

```
.
├── app/
│   ├── main.py         # API routes
│   ├── config.py       # Environment settings
│   ├── llm.py          # Gemini calls
│   ├── airtable.py     # Airtable operations
│   ├── notifier.py     # Notifications
│   └── form.html       # Feedback form
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.12 or Docker
- A Gemini API key
- An Airtable base with complaint, compliment and feature tables
- A Slack app with the `chat:write` scope
- A Gmail account with 2-Step Verification and an App Password

## Configuration

Copy `.env.example` to `.env` and fill in your values.

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Gemini API key |
| `GEMINI_MODEL` | Model name, such as `gemini-3.5-flash-lite` |
| `AIRTABLE_TOKEN` | Personal access token with `data.records:read` and `data.records:write` |
| `AIRTABLE_BASE_ID` | Base ID (starts with `app`) |
| `AIRTABLE_TABLE_COMPLAINT` | Complaint table ID |
| `AIRTABLE_TABLE_COMPLIMENT` | Compliment table ID |
| `AIRTABLE_TABLE_FEATURE` | Feature request table ID |
| `SLACK_BOT_TOKEN` | Bot token (starts with `xoxb-`) |
| `SLACK_CHANNEL_COMPLAINT` | Complaint channel ID |
| `SLACK_CHANNEL_FEATURE` | Feature request channel ID |
| `GMAIL_ADDRESS` | Sender email address |
| `GMAIL_APP_PASSWORD` | 16-character App Password |

Invite the bot to both Slack channels with `/invite @YourBotName`.

## Run Locally (Windows)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --env-file .env
```

On macOS or Linux, activate with `source venv/bin/activate`.

## Run with Docker

```bash
docker build -t feedback-agent .
docker run --env-file .env -p 8000:8000 feedback-agent
```

## Usage

- Feedback form: http://127.0.0.1:8000/form
- API documentation: http://127.0.0.1:8000/docs

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Health check |
| GET | `/form` | Feedback form |
| POST | `/feedback` | Submit feedback |

Example request body:

```json
{
  "full_name": "Test User",
  "email": "test@example.com",
  "feedback": "The app hangs on my phone."
}
```

## Troubleshooting

| Error | Fix |
|---|---|
| `Could not import module "main"` | Use `app.main:app` and run from the project root |
| Slack `not_in_channel` | Invite the bot to the channel |
| Gemini `401` | Check the key in `.env`, then restart the server |
| Gemini `503` | The model is busy; retry or change `GEMINI_MODEL` |

## Security

Never commit `.env`. If a key is exposed, revoke it and create a new one.
