from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tx_ref: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    merchant: Mapped[str] = mapped_column(String(80), index=True)
    gateway: Mapped[str] = mapped_column(String(32), index=True)  # UPI, Card, NetBanking, Wallet
    amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(24), index=True)   # success, failed, pending, refunded
    failure_reason: Mapped[str | None] = mapped_column(String(120), nullable=True)
    customer_email: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, index=True)


class GatewayMetric(Base):
    __tablename__ = "gateway_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    gateway: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(24))               # healthy, degraded, outage
    uptime_pct: Mapped[float] = mapped_column(Float)
    avg_latency_ms: Mapped[int] = mapped_column(Integer)
    error_rate_pct: Mapped[float] = mapped_column(Float)
    active_route: Mapped[str] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class IncidentEvent(Base):
    __tablename__ = "incident_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    event_type: Mapped[str] = mapped_column(String(24), index=True)  # timeline, webhook, fraud, dispute
    severity: Mapped[str] = mapped_column(String(16))                # critical, warning, info
    gateway: Mapped[str] = mapped_column(String(32))
    title: Mapped[str] = mapped_column(String(160))
    details: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, index=True)


class RefundRequest(Base):
    __tablename__ = "refund_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    refund_ref: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    tx_ref: Mapped[str] = mapped_column(String(32), index=True)
    merchant: Mapped[str] = mapped_column(String(80))
    customer_name: Mapped[str] = mapped_column(String(80))
    amount: Mapped[float] = mapped_column(Float)
    reason: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(24), default="pending", index=True)  # pending, approved, skipped
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    actor: Mapped[str] = mapped_column(String(64), default="ops_lead@webmorph.io")
    action_type: Mapped[str] = mapped_column(String(48), index=True)
    target: Mapped[str] = mapped_column(String(80))
    summary: Mapped[str] = mapped_column(String(240))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, index=True)


class FeedbackLog(Base):
    __tablename__ = "feedback_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    intent: Mapped[str] = mapped_column(String(64), index=True)
    widget_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    action: Mapped[str] = mapped_column(String(24))  # pin, hide, upvote, downvote
    note: Mapped[str | None] = mapped_column(String(240), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)