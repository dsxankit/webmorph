from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models import FeedbackLog


def get_intent_preferences(db: Session, intent: str) -> dict[str, list[str]]:
    """
    Reads latest per-widget pin/hide preferences for an intent so manifest_builder
    can dynamically adapt widget inclusion and priority.
    """
    logs = (
        db.query(FeedbackLog)
        .filter(FeedbackLog.intent == intent, FeedbackLog.widget_id.isnot(None))
        .order_by(desc(FeedbackLog.created_at), desc(FeedbackLog.id))
        .all()
    )

    latest_state: dict[str, str] = {}
    for entry in logs:
        if entry.widget_id and entry.widget_id not in latest_state and entry.action in {"pin", "hide"}:
            latest_state[entry.widget_id] = entry.action

    pinned = [wid for wid, act in latest_state.items() if act == "pin"]
    hidden = [wid for wid, act in latest_state.items() if act == "hide"]
    return {"pinned": pinned, "hidden": hidden}


def record_feedback(
    db: Session,
    intent: str,
    action: str,
    widget_id: str | None = None,
    note: str | None = None,
) -> FeedbackLog:
    entry = FeedbackLog(intent=intent, widget_id=widget_id, action=action, note=note)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry