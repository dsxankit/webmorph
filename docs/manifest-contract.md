# WebMorph — UI Manifest Contract

The **UI Manifest** is the strict JSON contract between the FastAPI backend (`backend/app/schemas/manifest.py`) and the Vue 3 morphing shell. Every layout transformation, navigation structure, widget arrangement, and exposed action control is driven by this schema.

---

## 1. Request Contracts

### Morph Workspace — `POST /api/morph`

```json
{
  "prompt": "Investigate today's failed UPI transactions",
  "context": {
    "device": "desktop",
    "urgency": "normal",
    "accessibility": false
  }
}
```

| Field | Type | Allowed Values / Constraints |
| :--- | :--- | :--- |
| `prompt` | `string` | Required, 1–300 characters. Natural-language operator objective. |
| `context.device` | `enum` | `"desktop"` \| `"mobile"` |
| `context.urgency` | `enum` | `"low"` \| `"normal"` \| `"high"` |
| `context.accessibility` | `boolean` | `true` \| `false` |

### Default Baseline — `GET /api/morph/default`

Accepts optional query parameters `device`, `urgency`, and `accessibility` and returns a `UIManifest` containing all **16 baseline dashboard widgets** (`intent: "default_dashboard"`, `primary_task_status: "Buried"`).

---

## 2. Response Schema (`UIManifest`)

| Field | Type | Description |
| :--- | :--- | :--- |
| `intent` | `string` | Classified task identifier (`investigate_failed_transactions`, `emergency_incident_response`, `executive_reporting`, `accessible_refund_processing`, `risk_and_fraud_review`, `default_dashboard`). |
| `confidence` | `float` | Classification confidence score between `0.0` and `1.0`. |
| `source` | `enum` | `"llm"` (Ollama structured output) \| `"deterministic"` (rule fallback) \| `"default"`. |
| `explanation` | `string` | Human-readable explanation powering the **"Why this layout?"** panel. |
| `extracted_filters` | `object` | Optional extracted query filters (e.g., `{"gateway": "UPI"}`) forwarded to `GET /api/ops/dashboard`. |
| `context` | `ContextState` | Effective resolved context after applying intent-inferred urgency or accessibility cues. |
| `layout` | `LayoutSpec` | Visual template (`default`, `investigation`, `emergency`, `executive`, `accessible`), density (`compact`, `comfortable`, `accessible`), grid `columns` (`1`–`12`), and `high_contrast` flag. |
| `navigation` | `NavigationSpec` | Navigation mode (`categories`, `workflow`, `emergency`, `outline`, `wizard`), initial `active_step`, and ordered `steps` array. |
| `widgets` | `WidgetSpec[]` | Ordered list of validated widgets to render, each with `id`, `title`, `category`, `step`, `priority` (`1..N`), `span` (`1..12`), and `props`. |
| `controls` | `string[]` | Policy-approved operational controls exposed to widgets. |
| `metrics` | `TransformationMetrics` | Live-calculated metrics: `default_widgets` (`16`), `visible_widgets`, `hidden_irrelevant_widgets`, `noise_reduction_pct`, `navigation_steps`, `primary_task_status` (`"Buried"` \| `"Prioritized"`). |
| `adaptation_applied` | `string[]` | Transparent list of context precedence rules and learned user overrides applied (e.g., `"boosted:event_timeline (user_pinned)"`). |

---

## 3. Allowed Widget Identifiers (`WIDGET_CATALOG`)

The backend strictly validates every widget ID before returning a manifest.

**16 Baseline Dashboard Widgets:**
`revenue_kpi`, `transaction_volume`, `success_failure_rate`, `gateway_health`, `gateway_latency`, `failed_tx_table`, `root_cause_chart`, `settlement_queue`, `refund_queue`, `dispute_tickets`, `fraud_alerts`, `webhook_logs`, `merchant_performance`, `event_timeline`, `audit_trail`, `export_center`

**2 Task-Injected Operational Widgets (Hidden in Default View):**
`emergency_alert`, `resolution_panel`

---

## 4. Permitted Action Controls (`action_policy.py`)

| Intent | Permitted Controls |
| :--- | :--- |
| `default_dashboard` | `gateway_filter`, `export_csv` |
| `investigate_failed_transactions` | `gateway_filter`, `bulk_retry`, `escalate_incident` |
| `emergency_incident_response` | `gateway_failover`, `bulk_retry`, `escalate_incident` |
| `executive_reporting` | `export_csv`, `export_json` |
| `accessible_refund_processing` | `approve_refund`, `skip_refund` |
| `risk_and_fraud_review` | `gateway_filter`, `escalate_incident` |

When `context.accessibility` is `true`, controls are automatically intersected with `ACCESSIBLE_SAFE_CONTROLS`: `approve_refund`, `skip_refund`, `gateway_failover`, `escalate_incident`, `export_csv`.

---

## 5. Concrete Manifest Examples

### Example A: Transaction Investigation (Desktop, Normal, With Learned Pin)

```json
{
  "intent": "investigate_failed_transactions",
  "confidence": 0.96,
  "source": "llm",
  "explanation": "The operator wants to diagnose failed UPI transactions and resolve them. Prioritized Related Event Timeline, Failed Transactions, Root Cause Breakdown and hid 12 unrelated widgets (75.0% clutter reduction).",
  "extracted_filters": {
    "gateway": "UPI"
  },
  "context": {
    "device": "desktop",
    "urgency": "normal",
    "accessibility": false
  },
  "layout": {
    "template": "investigation",
    "density": "comfortable",
    "columns": 12,
    "high_contrast": false
  },
  "navigation": {
    "type": "workflow",
    "active_step": "failed_transactions",
    "steps": [
      "failed_transactions",
      "root_cause",
      "related_events",
      "resolution"
    ]
  },
  "widgets": [
    {
      "id": "event_timeline",
      "title": "Related Event Timeline",
      "category": "Investigation",
      "step": "related_events",
      "priority": 1,
      "span": 8,
      "props": { "filter_gateway": "UPI" }
    },
    {
      "id": "failed_tx_table",
      "title": "Failed Transactions",
      "category": "Transactions",
      "step": "failed_transactions",
      "priority": 2,
      "span": 4,
      "props": { "filter_gateway": "UPI" }
    },
    {
      "id": "root_cause_chart",
      "title": "Root Cause Breakdown",
      "category": "Investigation",
      "step": "root_cause",
      "priority": 3,
      "span": 4,
      "props": { "filter_gateway": "UPI" }
    },
    {
      "id": "resolution_panel",
      "title": "Incident Resolution Controls",
      "category": "Resolution",
      "step": "resolution",
      "priority": 4,
      "span": 8,
      "props": { "filter_gateway": "UPI" }
    }
  ],
  "controls": [
    "gateway_filter",
    "bulk_retry",
    "escalate_incident"
  ],
  "metrics": {
    "default_widgets": 16,
    "visible_widgets": 4,
    "hidden_irrelevant_widgets": 12,
    "noise_reduction_pct": 75.0,
    "navigation_steps": 4,
    "primary_task_status": "Prioritized"
  },
  "adaptation_applied": [
    "boosted:event_timeline (user_pinned)"
  ]
}
```

### Example B: Accessible Refund Processing (High-Contrast Guided Wizard)

```json
{
  "intent": "accessible_refund_processing",
  "confidence": 0.98,
  "source": "llm",
  "explanation": "The operator requested refund approvals in a large high-contrast interface. Prioritized Customer Refund Queue, Compliance Audit Trail and hid 14 unrelated widgets (87.5% clutter reduction). Applied high-contrast single-column guided wizard for accessibility.",
  "extracted_filters": {},
  "context": {
    "device": "desktop",
    "urgency": "normal",
    "accessibility": true
  },
  "layout": {
    "template": "accessible",
    "density": "accessible",
    "columns": 1,
    "high_contrast": true
  },
  "navigation": {
    "type": "wizard",
    "active_step": "review_queue",
    "steps": [
      "review_queue",
      "verify_reason",
      "confirm_refund"
    ]
  },
  "widgets": [
    {
      "id": "refund_queue",
      "title": "Customer Refund Queue",
      "category": "Customer Ops",
      "step": "review_queue",
      "priority": 1,
      "span": 12,
      "props": { "filter_gateway": null }
    },
    {
      "id": "audit_trail",
      "title": "Compliance Audit Trail",
      "category": "Compliance",
      "step": "confirm_refund",
      "priority": 2,
      "span": 12,
      "props": { "filter_gateway": null }
    }
  ],
  "controls": [
    "approve_refund",
    "skip_refund"
  ],
  "metrics": {
    "default_widgets": 16,
    "visible_widgets": 2,
    "hidden_irrelevant_widgets": 14,
    "noise_reduction_pct": 87.5,
    "navigation_steps": 3,
    "primary_task_status": "Prioritized"
  },
  "adaptation_applied": [
    "Enabled accessibility mode based on user request.",
    "Accessibility precedence enforced: high-contrast single-column guided wizard with simplified controls."
  ]
}
```

---

## 6. Feedback & Adaptation Contract

### Record Feedback — `POST /api/feedback`

```json
{
  "intent": "investigate_failed_transactions",
  "action": "pin",
  "widget_id": "event_timeline",
  "note": null
}
```

- `action`: `"pin"` | `"hide"` | `"upvote"` | `"downvote"`
- `widget_id`: Required and validated against `WIDGET_CATALOG` for `"pin"` and `"hide"`.

### Reset Learned Preferences — `DELETE /api/feedback/{intent}`

Clears persisted `pin` and `hide` overrides for the specified intent so subsequent `POST /api/morph` calls revert to the default intent blueprint.