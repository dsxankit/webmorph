import logging
import time
from typing import Literal

import httpx
from pydantic import BaseModel, Field

from app.config import settings
from app.schemas.context import ContextState, UrgencyLevel

logger = logging.getLogger("webmorph.intent_engine")

AllowedIntent = Literal[
    "investigate_failed_transactions",
    "emergency_incident_response",
    "executive_reporting",
    "accessible_refund_processing",
    "risk_and_fraud_review",
    "out_of_scope",
]


class LLMIntentPayload(BaseModel):
    intent: AllowedIntent
    confidence: float = Field(ge=0.0, le=1.0)
    inferred_urgency: Literal["low", "normal", "high", "none"] = "none"
    inferred_accessibility: bool = False
    gateway_filter: Literal["UPI", "Card", "NetBanking", "Wallet", "none"] = "none"
    reasoning: str = Field(min_length=10, max_length=240)


class IntentResult(BaseModel):
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    inferred_urgency: UrgencyLevel | None = None
    inferred_accessibility: bool = False
    extracted_filters: dict = Field(default_factory=dict)
    reasoning: str
    source: Literal["deterministic", "llm"] = "deterministic"


SYSTEM_PROMPT = """You are the intent classification engine for WebMorph, a FinTech Payment & Incident Operations Command Center.
Your ONLY job is to classify the operator's natural-language goal into one of the 5 allowed intents and extract structured context signals.

Allowed intents:
1. "investigate_failed_transactions": Analyzing failed payments, root causes, error codes, declines, or retrying failed transactions.
2. "emergency_incident_response": Urgent gateway outages, timeout spikes, high latency emergencies, or immediate traffic failover.
3. "executive_reporting": CFO summaries, daily settlements, revenue overviews, merchant trends, or exporting financial reports.
4. "accessible_refund_processing": Reviewing, approving, or skipping pending customer refund requests or debit reversals.
5. "risk_and_fraud_review": Investigating suspicious transactions, card BIN velocity spikes, chargebacks, or customer dispute tickets.
6. "out_of_scope": Requests unrelated to FinTech payment operations, incidents, reporting, refunds, or fraud (e.g., general coding, trivia, weather, casual chat).

Rules:
- Set "inferred_urgency" to "high" if the prompt implies an active outage, spike, emergency, fraud attack, or immediate escalation; "low" for routine reporting; otherwise "none".
- Set "inferred_accessibility" to true ONLY if the user asks for accessible, simplified, high-contrast, large-text, or step-by-step guided mode.
- Set "gateway_filter" to "UPI", "Card", "NetBanking", or "Wallet" ONLY if explicitly mentioned or clearly implied; otherwise "none".
- Write ONE short sentence (under 25 words) for "reasoning".
- Output ONLY valid JSON matching the required schema."""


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

def _has_accessibility_cue(text: str) -> bool:
    t = text.lower()
    return any(
        k in t
        for k in [
            "accessible",
            "accessibility",
            "high contrast",
            "high-contrast",
            "simple mode",
            "large text",
            "large high-contrast",
            "wizard",
            "guided",
        ]
    )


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

    return IntentResult(
            intent="out_of_scope",
            confidence=0.9,
            inferred_urgency=None,
            inferred_accessibility=False,
            extracted_filters={},
            reasoning="This prompt is outside payment and incident operations, so the default 16-widget workspace was kept.",
            source="deterministic",
        )




async def classify_intent_ollama(prompt: str, context: ContextState) -> IntentResult:
    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
    user_message = (
        f"Operator prompt: {prompt.strip()}\n"
        f"Current UI context: device={context.device}, urgency={context.urgency}, accessibility={context.accessibility}"
    )

    payload = {
        "model": settings.ollama_model,
        "stream": False,
        "format": LLMIntentPayload.model_json_schema(),
        "options": {
            "temperature": 0.1,
            "num_predict": 300,
        },
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    }

    started = time.perf_counter()
    async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

    raw_content = data["message"]["content"].strip()
    parsed = LLMIntentPayload.model_validate_json(raw_content)
    elapsed_ms = round((time.perf_counter() - started) * 1000)

    logger.info(
        "Ollama classified intent=%s (%.2f) filter=%s in %dms",
        parsed.intent,
        parsed.confidence,
        parsed.gateway_filter,
        elapsed_ms,
    )

    extracted_filters = {}
    if parsed.gateway_filter != "none":
        extracted_filters["gateway"] = parsed.gateway_filter
    else:
        fallback_gw = _extract_gateway_filter(prompt.lower())
        if fallback_gw:
            extracted_filters["gateway"] = fallback_gw

    return IntentResult(
        intent=parsed.intent,
        confidence=parsed.confidence,
        inferred_urgency=None if parsed.inferred_urgency == "none" else parsed.inferred_urgency,
        inferred_accessibility=parsed.inferred_accessibility or _has_accessibility_cue(prompt),
        extracted_filters=extracted_filters,
        reasoning=parsed.reasoning,
        source="llm",
    )


async def check_llm_health() -> dict:
    if not settings.llm_enabled or settings.llm_provider.lower() != "ollama":
        return {"reachable": False, "mode": "deterministic_only", "model_ready": False}

    url = f"{settings.ollama_base_url.rstrip('/')}/api/tags"
    try:
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            models = [m.get("name", "") for m in resp.json().get("models", [])]
            model_ready = any(
                m == settings.ollama_model or m.startswith(f"{settings.ollama_model}:")
                for m in models
            )
            return {
                "reachable": True,
                "mode": "ollama",
                "model": settings.ollama_model,
                "model_ready": model_ready,
            }
    except Exception as exc:
        return {
            "reachable": False,
            "mode": "deterministic_fallback",
            "model": settings.ollama_model,
            "model_ready": False,
            "detail": str(exc),
        }




async def classify_intent(prompt: str, context: ContextState) -> IntentResult:
    if settings.llm_enabled and settings.llm_provider.lower() == "ollama":
        try:
            return await classify_intent_ollama(prompt, context)
        except Exception as exc:
            logger.warning("Ollama intent classification failed (%s); falling back to deterministic engine.", exc)

    return classify_intent_deterministic(prompt, context)