"""The 'door': FastAPI routes only. No business logic here."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware 
# CORSMidddleware handles that which website may call your server.
from fastapi.responses import FileResponse

from app.agent import run_agent
from app.schemas import FeedbackRequest, FeedbackResponse

app = FastAPI(title="Customer Feedback Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deploying
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "ok"}


@app.get("/form")
def form():
    """Simple HTML form, like the n8n form trigger."""
    return FileResponse(Path(__file__).parent / "form.html")


@app.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(req: FeedbackRequest):
    try:
        return run_agent(req.full_name, req.email, req.feedback)
    except Exception as e:  # Airtable/Gemini failures
        raise HTTPException(status_code=500, detail=str(e))
