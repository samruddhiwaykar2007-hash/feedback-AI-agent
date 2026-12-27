"""Shapes of the data going in and out of the API."""
from pydantic import BaseModel, EmailStr


class FeedbackRequest(BaseModel):
    full_name: str
    email: EmailStr
    feedback: str


class FeedbackResponse(BaseModel):
    category: str
    occurrence_count: int | None = None
    actions: list[str]
