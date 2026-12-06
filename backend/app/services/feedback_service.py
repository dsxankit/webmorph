from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models import FeedbackLog


def get_intent_preferences(db: Session, intent: str) -> dict[str, list[str]]:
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


def clear_intent_preferences(db: Session, intent: str) -> int:
    deleted = (
        db.query(FeedbackLog)
        .filter(FeedbackLog.intent == intent, FeedbackLog.action.in_(["pin", "hide"]))
        .delete(synchronize_session=False)
    )
    db.commit()
    return deleted


def list_recent_feedback(db: Session, limit: int = 20) -> list[dict]:
    rows = db.query(FeedbackLog).order_by(desc(FeedbackLog.created_at), desc(FeedbackLog.id)).limit(limit).all()
    return [
        {
            "id": r.id,
            "intent": r.intent,
            "widget_id": r.widget_id,
            "action": r.action,
            "note": r.note,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]