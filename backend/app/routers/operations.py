from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.seed import seed_database
from app.schemas.operations import (
    ActionResponse,
    EscalateActionRequest,
    ExportActionRequest,
    FailoverActionRequest,
    RefundActionRequest,
    RetryActionRequest,
)
from app.services import ops_service

router = APIRouter(prefix="/api/ops", tags=["operations"])


@router.get("/dashboard")
def read_dashboard(
    gateway: str | None = Query(default=None, description="Optional gateway filter (UPI, Card, NetBanking, Wallet)"),
    db: Session = Depends(get_db),
):
    return ops_service.get_dashboard_data(db, gateway_filter=gateway)


@router.post("/actions/retry", response_model=ActionResponse)
def action_retry(body: RetryActionRequest, db: Session = Depends(get_db)):
    return ops_service.retry_failed_transactions(db, gateway=body.gateway, tx_refs=body.tx_refs)


@router.post("/actions/failover", response_model=ActionResponse)
def action_failover(body: FailoverActionRequest, db: Session = Depends(get_db)):
    return ops_service.trigger_gateway_failover(db, gateway=body.gateway, fallback_route=body.fallback_route)


@router.post("/actions/refund", response_model=ActionResponse)
def action_refund(body: RefundActionRequest, db: Session = Depends(get_db)):
    return ops_service.process_refund(db, refund_id=body.refund_id, decision=body.decision)


@router.post("/actions/escalate", response_model=ActionResponse)
def action_escalate(body: EscalateActionRequest, db: Session = Depends(get_db)):
    return ops_service.escalate_incident(db, gateway=body.gateway, severity=body.severity, note=body.note)


@router.post("/actions/export", response_model=ActionResponse)
def action_export(body: ExportActionRequest, db: Session = Depends(get_db)):
    return ops_service.export_report(db, report_type=body.report_type, fmt=body.format)


@router.post("/reset-seed")
def reset_demo_data(db: Session = Depends(get_db)):
    return seed_database(db, force_reset=True)