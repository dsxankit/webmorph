# WebMorph — System Architecture

WebMorph (**Payment & Incident Operations Command Center**) is an intent-driven adaptive web platform built for **SNH-WD-02**. Instead of relying on responsive CSS breakpoints alone, it restructures navigation, widget hierarchy, interaction sequence, UI density, and permitted controls at runtime using a server-validated JSON UI Manifest.

---

## 1. Core Architectural Principle

**Separate AI intent interpretation from deterministic UI policy enforcement.**

Large language models excel at understanding unstructured human goals, but they are unreliable at enforcing layout invariants, accessibility guarantees, and security permissions. WebMorph enforces a strict boundary:

- The **LLM (`intent_engine.py`)** only classifies natural-language goals and extracts structured context signals. It **never** emits HTML, CSS, JavaScript, or executable Vue templates.
- **Deterministic Python services (`context_resolver.py`, `action_policy.py`, `manifest_builder.py`)** control every layout rule, accessibility override, widget allowlist, and control permission.
- The **Vue 3 frontend** strictly renders pre-registered components from `widgetRegistry.js` according to the validated `UIManifest`.

---

## 2. End-to-End Processing Pipeline

```text
┌───────────────────────────────────────────────────────────────┐
│ 1. User Input + Context (Vue 3 Shell)                         │
│    Natural-language prompt + Device / Urgency / Accessibility │
└───────────────────────────────┬───────────────────────────────┘
                                │ POST /api/morph
                                ▼
┌───────────────────────────────────────────────────────────────┐
│ 2. Intent Engine (backend/app/services/intent_engine.py)      │
│    • Primary: Ollama (qwen3:4b-instruct) JSON Schema output   │
│    • Hybrid cues: Explicit gateway & accessibility guards     │
│    • Fallback: Deterministic keyword classifier on timeout    │
└───────────────────────────────┬───────────────────────────────┘
                                │ IntentResult
                                ▼
┌───────────────────────────────────────────────────────────────┐
│ 3. Context Resolver (backend/app/services/context_resolver.py)│
│    Enforces strict precedence:                                │
│      Accessibility  >  High Urgency  >  Mobile Device         │
└───────────────────────────────┬───────────────────────────────┘
                                │ ResolvedPolicy
                                ▼
┌───────────────────────────────────────────────────────────────┐
│ 4. Manifest Builder + Action Policy + Feedback Service        │
│    • Merges intent blueprint + emergency alert injection      │
│    • Applies persisted SQLite pin/hide user preferences       │
│    • Validates widgets & controls against action_policy.py    │
│    • Auto-balances 12-col CSS Grid rows & calculates metrics  │
└───────────────────────────────┬───────────────────────────────┘
                                │ Validated Pydantic UIManifest
                                ▼
┌───────────────────────────────────────────────────────────────┐
│ 5. Vue 3 Morphing Shell (frontend/src/components/shell/)      │
│    • DynamicNav morphs menus -> stepper / emergency / wizard  │
│    • MorphExplainer renders reasoning + live clutter metrics  │
│    • MorphGrid animates CSS Grid layout via <TransitionGroup> │
└───────────────────────────────────────────────────────────────┘
```

---

## 3. Backend Components (`backend/app/`)

| Layer | Module | Responsibility |
| :--- | :--- | :--- |
| **Intent Classification** | `services/intent_engine.py` | Calls local Ollama `/api/chat` with `LLMIntentPayload.model_json_schema()` and low temperature (`0.1`). Automatically falls back to deterministic classification if Ollama is unreachable or times out. |
| **Context Precedence** | `services/context_resolver.py` | Resolves conflicting UI constraints deterministically (see Section 4). |
| **Security & Guardrails** | `policies/action_policy.py` | Maintains the 18-widget allowlist (`WIDGET_CATALOG`), per-intent permitted actions (`INTENT_CONTROL_POLICY`), and simplified controls allowed under accessibility mode (`ACCESSIBLE_SAFE_CONTROLS`). |
| **User Adaptation** | `services/feedback_service.py` | Persists `pin`, `hide`, `upvote`, and `downvote` actions in SQLite (`feedback_logs`) and serves active overrides per intent. |
| **Manifest Assembly** | `services/manifest_builder.py` | Single source of truth for both the 16-widget cluttered baseline (`GET /api/morph/default`) and morphed workspaces (`POST /api/morph`). Computes live transformation metrics and plain-English *"Why this layout?"* explanations. |
| **Operations Engine** | `services/ops_service.py` | Aggregates live dashboard data from SQLite for all 18 widgets and executes safe simulated actions (`retry`, `failover`, `refund`, `escalate`, `export`) with mandatory `AuditLog` entries. |

---

## 4. Deterministic Context Precedence Rules

When multiple signals conflict, `context_resolver.py` enforces the following hierarchy:

1. **Accessibility (Highest Precedence):** Forces `template="accessible"`, `density="accessible"`, `columns=1`, `high_contrast=true`, `navigation.type="wizard"`, and restricts controls to `ACCESSIBLE_SAFE_CONTROLS`. Even during a high-urgency outage, emergency alerts are retained without breaking accessible spacing, typography, or control simplicity.
2. **High Urgency (Second Precedence):** Injects `emergency_alert` at Priority 1, caps visible widgets (`<= 4`), enables `escalate_incident`, and (when accessibility is off) switches to compact density and the emergency navigation strip.
3. **Mobile Device (Base Viewport Rule):** Constrains the layout to `columns=1`, applies compact spacing, trims secondary widgets (`<= 3`), and activates the mobile viewport simulator frame in the frontend.

---

## 5. Frontend Morphing Architecture (`frontend/src/`)

- **Centralized Reactive State (`stores/morphStore.js`):** Holds the active `UIManifest`, live `opsData`, manual `ContextBar` toggles (kept separate from transient inferred overrides so one urgent prompt never hijacks subsequent tasks), and feedback/action triggers.
- **Adaptive Layout Composable (`composables/useAdaptiveLayout.js`):** Translates manifest layout properties (`template`, `density`, `columns`, `span`) into static Tailwind v4 utility classes and CSS custom properties (`--wm-gap`, `--wm-card-pad`, `--wm-font-size`).
- **Component Registry (`registry/widgetRegistry.js`):** Maps backend widget IDs to 16 baseline dashboard widgets plus 2 task-injected operational widgets (`EmergencyAlert.vue`, `ResolutionPanel.vue`).
- **Dynamic Morphing Shell (`components/shell/`):**
  - `ContextBar.vue`: Direct simulator toggles for Desktop/Mobile, Low/Normal/High urgency, Accessibility, 16-Widget Default reset, and synthetic DB reset.
  - `IntentBar.vue`: Free-text intent input + 4 quick-demo scenario chips.
  - `DynamicNav.vue`: Reconfigures navigation between static category menus, clickable workflow steppers, emergency strips, executive outlines, and guided step-by-step wizards.
  - `MorphExplainer.vue`: Displays transparent layout reasoning, active policy/adaptation chips, live transformation metrics, and `Yes / Tune / Reset Learned` feedback controls.
  - `MorphGrid.vue`: Renders prioritized widgets inside an animated CSS Grid (`<TransitionGroup name="morph">`) with per-widget **Pin (P1)** and **Hide** adaptation controls.

---

## 6. Data Model (`backend/app/db/models.py`)

Backed by SQLite via SQLAlchemy and seeded deterministically (`seed.py`) with 520 transactions including a simulated UPI HTTP 504 timeout spike:

- `transactions`: Payment records (`tx_ref`, `merchant`, `gateway`, `amount`, `status`, `failure_reason`).
- `gateway_metrics`: Live health, uptime, latency, error rate, and active route per payment rail.
- `incident_events`: Categorized operational logs (`timeline`, `webhook`, `fraud`, `dispute`).
- `refund_requests`: Customer refund queue (`pending`, `approved`, `skipped`) powering the accessible guided card workflow.
- `audit_logs`: Immutable trail of every simulated operator action (`bulk_retry`, `gateway_failover`, `refund_approved`, `escalate_incident`, `export_report`).
- `feedback_logs`: Stores per-intent widget `pin`/`hide` overrides and `upvote`/`downvote` layout ratings.