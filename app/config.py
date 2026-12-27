"""All settings in one place. Values come from the .env file."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Gemini ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

# --- Airtable ---
AIRTABLE_TOKEN = os.getenv("AIRTABLE_TOKEN")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
TABLE_COMPLAINT = os.getenv("AIRTABLE_TABLE_COMPLAINT")
TABLE_COMPLIMENT = os.getenv("AIRTABLE_TABLE_COMPLIMENT")
TABLE_FEATURE = os.getenv("AIRTABLE_TABLE_FEATURE")

# --- Slack ---
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_CHANNEL_COMPLAINT = os.getenv("SLACK_CHANNEL_COMPLAINT")
SLACK_CHANNEL_FEATURE = os.getenv("SLACK_CHANNEL_FEATURE")

# --- Gmail (SMTP) ---
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

# --- Business rules ---
HIGH_ATTENTION_THRESHOLD = 5   # same as your n8n If1 node (count >= 5)
MATCH_MIN_CONFIDENCE = 0.6     # ignore weak "same issue" matches
