# WebMorph — Payment & Incident Operations Command Center

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel)](https://webmorph-psi.vercel.app/)

- **Live Frontend:** [https://webmorph-psi.vercel.app/](https://webmorph-psi.vercel.app/)
- **Backend API Health:** [https://webmorph-sztz.onrender.com/api/health](https://webmorph-sztz.onrender.com/api/health)
- *(Note: The cloud demo runs the deterministic engine on Render's free tier; the first request may take 30–50 seconds to wake up.)*

WebMorph transforms an overloaded 16-widget FinTech payment operations dashboard into a focused, task-native workspace based on **user intent, device context, urgency, accessibility needs, and learned operator preferences**.

Rather than simply resizing cards with CSS media queries, WebMorph dynamically reconfigures **information hierarchy, widget selection, navigation structure, interaction sequence, UI density, and policy-gated action controls** in real time via a server-validated JSON UI Manifest.

---

## Key Capabilities

- **16-Widget Cluttered Baseline → Focused Task Workspace:** Starts with 16 static operational widgets across Finance, Analytics, Infrastructure, Transactions, Risk, Customer Ops, Compliance, and Reporting, then eliminates **68%–87% visual clutter** when an operator states a goal.
- **Hybrid AI + Deterministic Architecture:** Uses local **Ollama (`qwen3:4b-instruct`)** with strict Pydantic JSON-schema structured outputs to classify natural-language prompts and extract filters, backed by an automatic deterministic fallback if local inference is unavailable.
- **Strict Context Precedence (`Accessibility > Urgency > Device`):** Accessibility mode always enforces a high-contrast, single-column guided wizard with simplified controls—even during P1 high-urgency incidents.
- **Live Explainability & Transformation Metrics:** Displays a **"Why this layout?"** reasoning panel alongside live-calculated metrics (`Visible Widgets`, `Irrelevant Hidden`, `Noise Reduction %`, `Navigation Steps`, and `Primary Task Status`) derived directly from the rendered manifest.
- **Closed User Feedback & Adaptation Loop:** Operators can **Pin (P1)**, **Hide**, or rate (`Yes / Tune`) morphed layouts. Preferences persist in SQLite and actively reshape subsequent manifests for that intent, with a one-click **Reset Learned** control.
- **Safe Simulated Operations with Audit Trail:** Bulk payment retries, UPI route failovers, customer refund approvals/skips, incident escalations, and CSV/JSON report exports execute against seeded synthetic SQLite data and log every action to `AuditLog`.

---

## System Architecture

```text
User Prompt + Context (Device, Urgency, Accessibility)
  │
  ▼
Intent Engine (Ollama qwen3:4b-instruct JSON Schema / Deterministic Fallback)
  │   └── Outputs only structured classification JSON (never raw UI code)
  ▼
Context Resolver (Enforces Accessibility > Urgency > Device precedence)
  │
  ▼
Manifest Builder + Action Policy + Feedback Service (SQLite learned pins/hides)
  │   └── Outputs strictly validated Pydantic UIManifest JSON
  ▼
Vue 3 Morphing Shell (ContextBar + IntentBar + DynamicNav + MorphExplainer + MorphGrid)
```

---

## Four Primary Demo Scenarios

| Scenario | Prompt | Context | Interface Transformation |
| :--- | :--- | :--- | :--- |
| **1. Transaction Investigation** | `"Investigate today's failed transactions"` | Desktop · Normal | `16 → 4` widgets; 4-step workflow stepper (`Failed Tx → Root Cause → Related Events → Resolution`); gateway filters & bulk retry exposed. |
| **2. Emergency Incident Response** | `"UPI gateway timeout spike"` | Mobile · High Urgency | Single-column mobile viewport frame; compact density; red emergency strip; `Active Incident Alert` + 1-tap `Trigger Immediate Failover` injected. |
| **3. Executive Reporting** | `"Prepare CFO daily settlement summary"` | Desktop · Low Urgency | Spacious emerald executive outline (`Overview → Trends → Export`); debug controls stripped; 1-click CSV/JSON report export enabled. |
| **4. Accessible Refund Processing** | `"Process pending customer refunds"` | Desktop · Accessibility ON | High-contrast black/yellow theme; guided `Step 1 of 3` wizard; dense tables replaced by large `Approve Refund` / `Skip for Review` cards. |

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, SQLite, Pydantic v2, `httpx`, managed with [`uv`](https://docs.astral.sh/uv/)
- **AI Intent Engine:** Local Ollama (`qwen3:4b-instruct`) with JSON-schema structured output + deterministic rule fallback
- **Frontend:** Vue 3, Vite, Pinia, Tailwind CSS v4, Axios, `lucide-vue-next`

---

## Project Structure

```text
webmorph/
├── README.md
├── .env.example
├── backend/
│   ├── pyproject.toml
│   └── app/
│       ├── main.py                  # FastAPI entrypoint, CORS, DB lifespan
│       ├── config.py                # Environment & LLM settings
│       ├── db/                      # SQLite engine, ORM models, synthetic seeder
│       ├── schemas/                 # Context, UIManifest, and Operations contracts
│       ├── policies/                # Widget catalog allowlist & control permissions
│       ├── services/                # Intent engine, context resolver, manifest builder, ops, feedback
│       └── routers/                 # /api/morph, /api/ops, /api/feedback
├── frontend/
│   └── src/
│       ├── api/client.js            # Axios client proxied to FastAPI
│       ├── stores/morphStore.js     # Pinia state for manifest, context, ops & feedback
│       ├── registry/widgetRegistry.js
│       ├── composables/useAdaptiveLayout.js
│       ├── layouts/                 # Theme presets (default, investigation, emergency, executive, accessible)
│       └── components/
│           ├── shell/               # ContextBar, IntentBar, DynamicNav, MorphExplainer, MorphGrid
│           └── widgets/             # 16 default dashboard widgets + 2 task-injected widgets
└── docs/
    ├── architecture.md
    └── manifest-contract.md
```

---

## Local Setup & Running

### Prerequisites
- Python 3.11+ and [`uv`](https://docs.astral.sh/uv/)
- Node.js 18+
- *(Optional for live local LLM)* [Ollama](https://ollama.com/) with `ollama pull qwen3:4b-instruct`

### 1. Start the Backend (FastAPI + SQLite)
```bash
cd backend
cp ../.env.example .env
uv sync
uv run uvicorn app.main:app --reload --port 8000
```
On startup, SQLite (`webmorph.db`) initializes and automatically seeds **520 synthetic transactions** (including an active UPI 504 timeout cluster), 4 gateway health records, 12 pending customer refunds, fraud alerts, disputes, webhook logs, and audit entries.

### 2. Start the Frontend (Vue 3 + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** in your browser. Vite proxies all `/api/*` requests directly to `http://127.0.0.1:8000`.

---

## Key API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service status and live Ollama model reachability |
| `GET` | `/api/morph/default` | Returns the 16-widget default baseline manifest |
| `POST` | `/api/morph` | Classifies prompt, resolves context precedence, and returns a validated `UIManifest` |
| `GET` | `/api/ops/dashboard` | Returns live operational metrics and rows for all 18 widgets |
| `POST` | `/api/ops/actions/{type}` | Executes audited simulated actions (`retry`, `failover`, `refund`, `escalate`, `export`) |
| `POST` | `/api/ops/reset-seed` | Resets the synthetic SQLite dataset back to the active incident state |
| `POST` | `/api/feedback` | Persists widget `pin`/`hide` overrides and layout ratings (`upvote`/`downvote`) |
| `DELETE` | `/api/feedback/{intent}` | Clears learned pin/hide overrides for an intent |

---

## Documentation
- [`docs/architecture.md`](docs/architecture.md) — Separation of AI interpretation and deterministic UI policy enforcement
- [`docs/manifest-contract.md`](docs/manifest-contract.md) — Full `UIManifest` JSON contract specification