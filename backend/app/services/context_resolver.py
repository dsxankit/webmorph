from pydantic import BaseModel

from app.schemas.context import ContextState, UrgencyLevel
from app.schemas.manifest import DensityType, NavType, TemplateType
from app.services.intent_engine import IntentResult


class ResolvedPolicy(BaseModel):
    effective_context: ContextState
    template: TemplateType
    density: DensityType
    columns: int
    high_contrast: bool
    nav_type_override: NavType | None = None
    inject_emergency_alert: bool = False
    max_widgets: int = 6
    policy_notes: list[str] = []


TEMPLATE_BY_INTENT: dict[str, TemplateType] = {
    "investigate_failed_transactions": "investigation",
    "emergency_incident_response": "emergency",
    "executive_reporting": "executive",
    "accessible_refund_processing": "accessible",
    "risk_and_fraud_review": "investigation",
}


def resolve_context(intent_result: IntentResult, context: ContextState) -> ResolvedPolicy:
    """
    Deterministic layout precedence engine:
      1. Accessibility overrides density, column count, and navigation complexity.
      2. High urgency injects emergency alert and compacts layout (without breaking accessibility).
      3. Mobile constrains columns to 1 and trims secondary widgets.
    """
    policy_notes: list[str] = []

    effective_urgency: UrgencyLevel = context.urgency
    if intent_result.inferred_urgency == "high" and context.urgency != "high":
        effective_urgency = "high"
        policy_notes.append("Elevated urgency to HIGH based on intent keywords.")

    effective_accessibility = context.accessibility or intent_result.inferred_accessibility
    if intent_result.inferred_accessibility and not context.accessibility:
        policy_notes.append("Enabled accessibility mode based on user request.")

    effective_context = ContextState(
        device=context.device,
        urgency=effective_urgency,
        accessibility=effective_accessibility,
    )

    template: TemplateType = TEMPLATE_BY_INTENT.get(intent_result.intent, "investigation")
    density: DensityType = "comfortable"
    columns = 12
    high_contrast = False
    nav_type_override: NavType | None = None
    inject_emergency_alert = False
    max_widgets = 5

    # Rule 3 (Base): Mobile viewport adaptation
    if effective_context.device == "mobile":
        columns = 1
        density = "compact"
        max_widgets = 3
        policy_notes.append("Mobile context: switched to single-column stack and trimmed secondary panels.")

    # Rule 2: High urgency adaptation
    if effective_context.urgency == "high" or intent_result.intent == "emergency_incident_response":
        inject_emergency_alert = True
        max_widgets = min(max_widgets, 4)
        if not effective_context.accessibility:
            template = "emergency"
            density = "compact"
            nav_type_override = "emergency"
            policy_notes.append("High urgency: prioritized live alert banner, compact density, and immediate recovery controls.")

    # Rule 1 (Highest Precedence): Accessibility overrides density, layout columns, and nav complexity
    if effective_context.accessibility:
        template = "accessible"
        density = "accessible"
        columns = 1
        high_contrast = True
        nav_type_override = "wizard"
        max_widgets = 3
        policy_notes.append(
            "Accessibility precedence enforced: high-contrast single-column guided wizard with simplified controls."
        )
        if inject_emergency_alert:
            policy_notes.append(
                "Retained emergency alert banner at top while preserving accessible spacing and controls."
            )

    return ResolvedPolicy(
        effective_context=effective_context,
        template=template,
        density=density,
        columns=columns,
        high_contrast=high_contrast,
        nav_type_override=nav_type_override,
        inject_emergency_alert=inject_emergency_alert,
        max_widgets=max_widgets,
        policy_notes=policy_notes,
    )