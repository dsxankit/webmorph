from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.policies.action_policy import ALLOWED_WIDGET_IDS
from app.services import feedback_service

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


class FeedbackRequest(BaseModel):
    intent: str = Field(..., min_length=1, max_length=64)
    action: Literal["pin", "hide", "upvote", "downvote"]
    widget_id: str | None = None
    note: str | None = Field(default=None, max_length=240)


@router.post("")
def submit_feedback(body: FeedbackRequest, db: Session = Depends(get_db)):
    if body.action in {"pin", "hide"}:
        if not body.widget_id or body.widget_id not in ALLOWED_WIDGET_IDS:
            raise HTTPException(status_code=400, detail="Valid widget_id is required for pin/hide feedback.")

    entry = feedback_service.record_feedback(
        db=db,
        intent=body.intent,
        action=body.action,
        widget_id=body.widget_id,
        note=body.note,
    )
    return {
        "status": "ok",
        "id": entry.id,
        "intent": entry.intent,
        "action": entry.action,
        "widget_id": entry.widget_id,
    }


@router.delete("/{intent}")
def reset_intent_preferences(intent: str, db: Session = Depends(get_db)):
    cleared = feedback_service.clear_intent_preferences(db, intent=intent)
    return {"status": "ok", "intent": intent, "cleared_count": cleared}


@router.get("/history")
def get_feedback_history(db: Session = Depends(get_db)):
    return feedback_service.list_recent_feedback(db)