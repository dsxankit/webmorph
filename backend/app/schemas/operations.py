from typing import Literal
from pydantic import BaseModel, Field


class RetryActionRequest(BaseModel):
    gateway: str | None = Field(default="UPI", description="Gateway to retry failed transactions for")
    tx_refs: list[str] = Field(default_factory=list, description="Specific transaction refs; empty retries top failed batch")


class FailoverActionRequest(BaseModel):
    gateway: str = Field(default="UPI")
    fallback_route: str = Field(default="NPCI-Backup-IN-South")


class RefundActionRequest(BaseModel):
    refund_id: int
    decision: Literal["approved", "skipped"]


class EscalateActionRequest(BaseModel):
    gateway: str = Field(default="UPI")
    severity: Literal["critical", "high", "normal"] = "critical"
    note: str = Field(default="Escalated to on-call SRE and payment gateway partner.")


class ExportActionRequest(BaseModel):
    report_type: Literal["cfo_settlement", "failed_transactions", "audit_trail"] = "cfo_settlement"
    format: Literal["csv", "json"] = "csv"


class ActionResponse(BaseModel):
    status: str
    action_type: str
    message: str
    affected_count: int = 0
    audit_id: int | None = None
    payload: dict | None = None