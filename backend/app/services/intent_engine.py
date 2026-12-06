from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.context import ContextState, UrgencyLevel


class IntentResult(BaseModel):
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    inferred_urgency: UrgencyLevel | None = None
    inferred_accessibility: bool = False
    extracted_filters: dict = Field(default_factory=dict)
    reasoning: str
    source: Literal["deterministic", "llm"] = "deterministic"


def _extract_gateway_filter(text: str) -> str | None:
    if "upi" in text:
        return "UPI"
    if "card" in text or "visa" in text or "mastercard" in text or "3ds" in text:
        return "Card"
    if "netbanking" in text or "net banking" in text:
        return "NetBanking"
    if "wallet" in text:
        return "Wallet"
    return None


def classify_intent_deterministic(prompt: str, context: ContextState) -> IntentResult:
    text = prompt.strip().lower()
    gateway = _extract_gateway_filter(text)
    filters = {"gateway": gateway} if gateway else {}

    inferred_urgency: UrgencyLevel | None = None
    if any(k in text for k in ["urgent", "emergency", "outage", "spike", "down", "critical", "p1", "immediately"]):
        inferred_urgency = "high"

    inferred_accessibility = any(
        k in text for k in ["accessible", "high contrast", "simple mode", "large text", "wizard", "guided"]
    )

    # Scenario 2: Emergency Incident Response
    if any(k in text for k in ["timeout spike", "outage", "gateway down", "failover", "emergency", "latency spike"]):
        return IntentResult(
            intent="emergency_incident_response",
            confidence=0.95,
            inferred_urgency="high",
            inferred_accessibility=inferred_accessibility,
            extracted_filters=filters or {"gateway": "UPI"},
            reasoning="Detected an active gateway degradation or outage response request requiring immediate failover controls.",
            source="deterministic",
        )

    # Scenario 4: Accessible Refund Processing
    if any(k in text for k in ["refund", "reversal", "customer payout", "pending refund"]):
        return IntentResult(
            intent="accessible_refund_processing",
            confidence=0.94,
            inferred_urgency=inferred_urgency,
            inferred_accessibility=True if (inferred_accessibility or context.accessibility) else False,
            extracted_filters=filters,
            reasoning="Detected a customer refund processing workflow suited for focused, step-by-step approval.",
            source="deterministic",
        )

    # Scenario 3: Executive Reporting
    if any(k in text for k in ["cfo", "settlement", "executive", "summary", "daily report", "export", "revenue report"]):
        return IntentResult(
            intent="executive_reporting",
            confidence=0.93,
            inferred_urgency="low" if inferred_urgency is None else inferred_urgency,
            inferred_accessibility=inferred_accessibility,
            extracted_filters=filters,
            reasoning="Detected an executive financial reporting task prioritizing settlement totals, trends, and clean exports.",
            source="deterministic",
        )

    # Bonus Scenario: Risk & Fraud Review
    if any(k in text for k in ["fraud", "suspicious", "chargeback", "dispute", "risk", "bin"]):
        return IntentResult(
            intent="risk_and_fraud_review",
            confidence=0.91,
            inferred_urgency=inferred_urgency or "high",
            inferred_accessibility=inferred_accessibility,
            extracted_filters=filters,
            reasoning="Detected a risk and dispute review request prioritizing fraud alerts, disputes, and audit history.",
            source="deterministic",
        )

    # Scenario 1: Transaction Investigation (default operational investigation)
    if any(k in text for k in ["fail", "failed", "investigate", "root cause", "error", "transaction", "declined", "timeout"]):
        return IntentResult(
            intent="investigate_failed_transactions",
            confidence=0.94,
            inferred_urgency=inferred_urgency,
            inferred_accessibility=inferred_accessibility,
            extracted_filters=filters,
            reasoning="Detected a failed-transaction investigation requiring failure tables, root-cause charts, timeline logs, and retry actions.",
            source="deterministic",
        )

    # Fallback: general investigation with lower confidence
    return IntentResult(
        intent="investigate_failed_transactions",
        confidence=0.72,
        inferred_urgency=inferred_urgency,
        inferred_accessibility=inferred_accessibility,
        extracted_filters=filters,
        reasoning="Mapped general operational request to the focused investigation workspace to eliminate dashboard noise.",
        source="deterministic",
    )


async def classify_intent(prompt: str, context: ContextState) -> IntentResult:
    """
    Phase 2 uses deterministic classification so the morph engine is 100% verifiable
    before wiring Ollama/LLM inference in Phase 4.
    """
    return classify_intent_deterministic(prompt, context)