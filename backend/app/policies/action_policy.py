# All 16 default dashboard widgets + 2 task-injected operational widgets
WIDGET_CATALOG: dict[str, dict[str, str]] = {
    "revenue_kpi": {"title": "Revenue KPI", "category": "Finance"},
    "transaction_volume": {"title": "Transaction Volume", "category": "Analytics"},
    "success_failure_rate": {"title": "Success / Failure Rate", "category": "Analytics"},
    "gateway_health": {"title": "Gateway Health", "category": "Infrastructure"},
    "gateway_latency": {"title": "Gateway Latency", "category": "Infrastructure"},
    "failed_tx_table": {"title": "Failed Transactions", "category": "Transactions"},
    "root_cause_chart": {"title": "Root Cause Breakdown", "category": "Investigation"},
    "settlement_queue": {"title": "Settlement Queue", "category": "Finance"},
    "refund_queue": {"title": "Customer Refund Queue", "category": "Customer Ops"},
    "dispute_tickets": {"title": "Dispute Tickets", "category": "Customer Ops"},
    "fraud_alerts": {"title": "Fraud Alerts", "category": "Risk"},
    "webhook_logs": {"title": "Webhook Logs", "category": "Infrastructure"},
    "merchant_performance": {"title": "Merchant Performance", "category": "Analytics"},
    "event_timeline": {"title": "Related Event Timeline", "category": "Investigation"},
    "audit_trail": {"title": "Compliance Audit Trail", "category": "Compliance"},
    "export_center": {"title": "Report Export Center", "category": "Reporting"},
    # Task-injected operational widgets (hidden on cluttered default view)
    "emergency_alert": {"title": "Active Incident Alert", "category": "Emergency"},
    "resolution_panel": {"title": "Incident Resolution Controls", "category": "Resolution"},
}

DEFAULT_16_WIDGET_IDS: list[str] = [
    "revenue_kpi",
    "transaction_volume",
    "success_failure_rate",
    "gateway_health",
    "gateway_latency",
    "failed_tx_table",
    "root_cause_chart",
    "settlement_queue",
    "refund_queue",
    "dispute_tickets",
    "fraud_alerts",
    "webhook_logs",
    "merchant_performance",
    "event_timeline",
    "audit_trail",
    "export_center",
]

ALLOWED_WIDGET_IDS: set[str] = set(WIDGET_CATALOG.keys())

# Strict allowlist of controls permitted per intent
INTENT_CONTROL_POLICY: dict[str, list[str]] = {
    "default_dashboard": ["gateway_filter", "export_csv"],
    "investigate_failed_transactions": ["gateway_filter", "bulk_retry", "escalate_incident"],
    "emergency_incident_response": ["gateway_failover", "bulk_retry", "escalate_incident"],
    "executive_reporting": ["export_csv", "export_json"],
    "accessible_refund_processing": ["approve_refund", "skip_refund"],
    "risk_and_fraud_review": ["gateway_filter", "escalate_incident"],
}

# Controls safe to expose in simplified accessibility mode (no complex multi-filter bulk toolbars)
ACCESSIBLE_SAFE_CONTROLS: set[str] = {
    "approve_refund",
    "skip_refund",
    "gateway_failover",
    "escalate_incident",
    "export_csv",
}


def validate_widget_ids(widget_ids: list[str]) -> list[str]:
    return [wid for wid in widget_ids if wid in ALLOWED_WIDGET_IDS]


def resolve_permitted_controls(intent: str, accessibility: bool, urgency: str) -> list[str]:
    controls = list(INTENT_CONTROL_POLICY.get(intent, ["gateway_filter"]))

    if urgency == "high" and "escalate_incident" not in controls:
        controls.append("escalate_incident")

    if accessibility:
        simplified = [c for c in controls if c in ACCESSIBLE_SAFE_CONTROLS]
        return simplified or ["escalate_incident"]

    return controls