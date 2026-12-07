from sqlalchemy.orm import Session

from app.policies.action_policy import (
    DEFAULT_16_WIDGET_IDS,
    WIDGET_CATALOG,
    resolve_permitted_controls,
    validate_widget_ids,
)
from app.schemas.context import ContextState
from app.schemas.manifest import (
    LayoutSpec,
    NavigationSpec,
    TransformationMetrics,
    UIManifest,
    WidgetSpec,
)
from app.services.context_resolver import resolve_context
from app.services.feedback_service import get_intent_preferences
from app.services.intent_engine import IntentResult

# Base blueprints per intent (server-owned single source of truth)
INTENT_BLUEPRINTS: dict[str, dict] = {
    "investigate_failed_transactions": {
        "nav_type": "workflow",
        "steps": ["failed_transactions", "root_cause", "related_events", "resolution"],
        "widgets": [
            {"id": "failed_tx_table", "step": "failed_transactions", "span": 8},
            {"id": "root_cause_chart", "step": "root_cause", "span": 4},
            {"id": "event_timeline", "step": "related_events", "span": 8},
            {"id": "resolution_panel", "step": "resolution", "span": 4},
        ],
    },
    "emergency_incident_response": {
        "nav_type": "emergency",
        "steps": ["alert", "gateway_health", "resolution"],
        "widgets": [
            {"id": "emergency_alert", "step": "alert", "span": 12},
            {"id": "gateway_health", "step": "gateway_health", "span": 6},
            {"id": "resolution_panel", "step": "resolution", "span": 6},
            {"id": "gateway_latency", "step": "gateway_health", "span": 12},
        ],
    },
    "executive_reporting": {
        "nav_type": "outline",
        "steps": ["overview", "trends", "export"],
        "widgets": [
            {"id": "revenue_kpi", "step": "overview", "span": 6},
            {"id": "success_failure_rate", "step": "overview", "span": 6},
            {"id": "transaction_volume", "step": "trends", "span": 6},
            {"id": "settlement_queue", "step": "trends", "span": 6},
            {"id": "export_center", "step": "export", "span": 12},
        ],
    },
    "accessible_refund_processing": {
        "nav_type": "wizard",
        "steps": ["review_queue", "verify_reason", "confirm_refund"],
        "widgets": [
            {"id": "refund_queue", "step": "review_queue", "span": 12},
            {"id": "audit_trail", "step": "confirm_refund", "span": 12},
        ],
    },
    "risk_and_fraud_review": {
        "nav_type": "workflow",
        "steps": ["fraud_alerts", "disputes", "audit", "resolution"],
        "widgets": [
            {"id": "fraud_alerts", "step": "fraud_alerts", "span": 6},
            {"id": "dispute_tickets", "step": "disputes", "span": 6},
            {"id": "audit_trail", "step": "audit", "span": 8},
            {"id": "resolution_panel", "step": "resolution", "span": 4},
        ],
    },
}

DEFAULT_WIDGET_SPANS: dict[str, int] = {
    "revenue_kpi": 3,
    "transaction_volume": 3,
    "success_failure_rate": 3,
    "gateway_health": 3,
    "gateway_latency": 4,
    "failed_tx_table": 8,
    "root_cause_chart": 4,
    "settlement_queue": 4,
    "refund_queue": 4,
    "dispute_tickets": 4,
    "fraud_alerts": 4,
    "webhook_logs": 4,
    "merchant_performance": 6,
    "event_timeline": 6,
    "audit_trail": 6,
    "export_center": 6,
}


def build_default_manifest(context: ContextState | None = None) -> UIManifest:
    ctx = context or ContextState()
    cols = 1 if (ctx.device == "mobile" or ctx.accessibility) else 12
    density = "accessible" if ctx.accessibility else "compact"

    widgets: list[WidgetSpec] = []
    for idx, wid in enumerate(DEFAULT_16_WIDGET_IDS, start=1):
        meta = WIDGET_CATALOG[wid]
        widgets.append(
            WidgetSpec(
                id=wid,
                title=meta["title"],
                category=meta["category"],
                step=meta["category"].lower().replace(" ", "_"),
                priority=idx,
                span=12 if cols == 1 else DEFAULT_WIDGET_SPANS[wid],
            )
        )

    categories = ["Finance", "Analytics", "Infrastructure", "Transactions", "Investigation", "Customer Ops", "Risk", "Compliance", "Reporting"]
    return UIManifest(
        intent="default_dashboard",
        confidence=1.0,
        source="default",
        explanation="Displaying all 16 static FinTech operations widgets. Enter a task intent above to morph this workspace.",
        extracted_filters={},
        context=ctx,
        layout=LayoutSpec(
            template="default",
            density=density,
            columns=cols,
            high_contrast=ctx.accessibility,
        ),
        navigation=NavigationSpec(
            type="categories",
            active_step="all",
            steps=categories,
        ),
        widgets=widgets,
        controls=resolve_permitted_controls("default_dashboard", ctx.accessibility, ctx.urgency),
        metrics=TransformationMetrics(
            default_widgets=16,
            visible_widgets=16,
            hidden_irrelevant_widgets=0,
            noise_reduction_pct=0.0,
            navigation_steps=len(categories),
            primary_task_status="Buried",
        ),
        adaptation_applied=[],
    )


def build_morphed_manifest(db: Session, intent_result: IntentResult, context: ContextState) -> UIManifest:
    policy = resolve_context(intent_result, context)
    blueprint = INTENT_BLUEPRINTS.get(
        intent_result.intent,
        INTENT_BLUEPRINTS["investigate_failed_transactions"],
    )

    steps = list(blueprint["steps"])
    nav_type = policy.nav_type_override or blueprint["nav_type"]
    raw_widgets = [dict(w) for w in blueprint["widgets"]]
    adaptation_applied: list[str] = list(policy.policy_notes)

    # 1. Inject emergency alert banner when high urgency applies
    if policy.inject_emergency_alert and not any(w["id"] == "emergency_alert" for w in raw_widgets):
        raw_widgets.insert(0, {"id": "emergency_alert", "step": "alert", "span": 12})
        if "alert" not in steps:
            steps.insert(0, "alert")

    # 2. Apply persisted user feedback preferences (pin boosts priority; hide removes non-critical widgets)
    prefs = get_intent_preferences(db, intent_result.intent)
    hidden_ids = set(validate_widget_ids(prefs["hidden"]))
    pinned_ids = validate_widget_ids(prefs["pinned"])

    if hidden_ids:
        filtered = [w for w in raw_widgets if w["id"] not in hidden_ids]
        if filtered:
            raw_widgets = filtered
            for hid in hidden_ids:
                adaptation_applied.append(f"hidden:{hid} (user_dismissed)")

    for pid in reversed(pinned_ids):
        existing = next((w for w in raw_widgets if w["id"] == pid), None)
        if existing:
            raw_widgets.remove(existing)
            raw_widgets.insert(0, existing)
        else:
            raw_widgets.insert(0, {"id": pid, "step": steps[0], "span": 12})
        adaptation_applied.append(f"boosted:{pid} (user_pinned)")

    # 3. Enforce widget budget from Context Resolver & strict policy allowlist
    raw_widgets = [w for w in raw_widgets if w["id"] in WIDGET_CATALOG][: policy.max_widgets]

    # Ensure single-column layouts always use full span=12
    widgets: list[WidgetSpec] = []
    for idx, item in enumerate(raw_widgets, start=1):
        wid = item["id"]
        meta = WIDGET_CATALOG[wid]
        span = 12 if policy.columns == 1 else item["span"]
        widgets.append(
            WidgetSpec(
                id=wid,
                title=meta["title"],
                category=meta["category"],
                step=item["step"],
                priority=idx,
                span=span,
                props={"filter_gateway": intent_result.extracted_filters.get("gateway")},
            )
        )
    
    # Auto-balance trailing partial row on 12-column desktop layouts
    if policy.columns == 12 and widgets:
        row_sum = 0
        for w in widgets:
            if row_sum + w.span > 12:
                row_sum = w.span
            else:
                row_sum += w.span
        if 0 < row_sum < 12:
            widgets[-1].span = min(12, widgets[-1].span + (12 - row_sum))

    visible_count = len(widgets)
    hidden_irrelevant = max(0, 16 - visible_count)
    noise_reduction = round((hidden_irrelevant / 16) * 100, 1)

    # 4. Build transparent "Why this layout?" explanation
    widget_names = ", ".join(w.title for w in widgets[:3])
    explanation_parts = [
        intent_result.reasoning,
        f"Prioritized {widget_names} and hid {hidden_irrelevant} unrelated widgets ({noise_reduction}% clutter reduction).",
    ]
    if policy.effective_context.accessibility:
        explanation_parts.append("Applied high-contrast single-column guided wizard for accessibility.")
    elif policy.effective_context.device == "mobile":
        explanation_parts.append("Reflowed into a compact single-column mobile stack.")

    controls = resolve_permitted_controls(
        intent=intent_result.intent,
        accessibility=policy.effective_context.accessibility,
        urgency=policy.effective_context.urgency,
    )

    return UIManifest(
        intent=intent_result.intent,
        confidence=intent_result.confidence,
        source=intent_result.source,
        explanation=" ".join(explanation_parts),
        extracted_filters=intent_result.extracted_filters,
        context=policy.effective_context,
        layout=LayoutSpec(
            template=policy.template,
            density=policy.density,
            columns=policy.columns,
            high_contrast=policy.high_contrast,
        ),
        navigation=NavigationSpec(
            type=nav_type,
            active_step=steps[0],
            steps=steps,
        ),
        widgets=widgets,
        controls=controls,
        metrics=TransformationMetrics(
            default_widgets=16,
            visible_widgets=visible_count,
            hidden_irrelevant_widgets=hidden_irrelevant,
            noise_reduction_pct=noise_reduction,
            navigation_steps=len(steps),
            primary_task_status="Prioritized",
        ),
        adaptation_applied=adaptation_applied,
    )