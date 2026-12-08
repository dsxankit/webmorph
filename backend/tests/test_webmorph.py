import os
import sys
from pathlib import Path

# Ensure backend/ is on sys.path regardless of how pytest is invoked
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Force isolated test DB and deterministic mode before importing the FastAPI app
TEST_DB = BACKEND_DIR / "test_webmorph.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["LLM_ENABLED"] = "false"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    if TEST_DB.exists():
        TEST_DB.unlink()
    with TestClient(app) as test_client:
        yield test_client
    if TEST_DB.exists():
        TEST_DB.unlink()


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["llm"]["mode"] == "deterministic_only"


def test_default_dashboard_returns_all_16_widgets(client):
    res = client.get("/api/morph/default")
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "default_dashboard"
    assert len(data["widgets"]) == 16
    assert data["metrics"]["default_widgets"] == 16
    assert data["metrics"]["visible_widgets"] == 16
    assert data["metrics"]["noise_reduction_pct"] == 0.0
    assert data["metrics"]["primary_task_status"] == "Buried"


def test_investigation_morph_reduces_clutter_and_extracts_upi_filter(client):
    res = client.post(
        "/api/morph",
        json={
            "prompt": "Investigate today's failed UPI transactions",
            "context": {"device": "desktop", "urgency": "normal", "accessibility": False},
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "investigate_failed_transactions"
    assert data["extracted_filters"].get("gateway") == "UPI"
    assert data["navigation"]["type"] == "workflow"
    assert data["metrics"]["visible_widgets"] < 16
    assert data["metrics"]["noise_reduction_pct"] > 50.0
    assert "bulk_retry" in data["controls"]


def test_emergency_mobile_morph_enforces_single_column_and_alert_p1(client):
    res = client.post(
        "/api/morph",
        json={
            "prompt": "UPI gateway timeout spike",
            "context": {"device": "mobile", "urgency": "high", "accessibility": False},
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "emergency_incident_response"
    assert data["layout"]["columns"] == 1
    assert data["navigation"]["type"] == "emergency"
    assert data["widgets"][0]["id"] == "emergency_alert"
    assert "gateway_failover" in data["controls"]


def test_accessibility_overrides_high_urgency_precedence(client):
    # Even under a P1 high-urgency outage, Accessibility must win
    res = client.post(
        "/api/morph",
        json={
            "prompt": "UPI gateway timeout spike",
            "context": {"device": "desktop", "urgency": "high", "accessibility": True},
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["layout"]["high_contrast"] is True
    assert data["layout"]["density"] == "accessible"
    assert data["layout"]["columns"] == 1
    assert data["navigation"]["type"] == "wizard"


def test_out_of_scope_prompt_keeps_default_workspace(client):
    res = client.post(
        "/api/morph",
        json={
            "prompt": "can you write python code ?",
            "context": {"device": "desktop", "urgency": "normal", "accessibility": False},
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "default_dashboard"
    assert len(data["widgets"]) == 16
    assert "Unsupported prompt" in data["explanation"]


def test_feedback_pin_and_hide_adaptation_loop(client):
    intent = "investigate_failed_transactions"

    # Pin event_timeline to Priority 1 and hide root_cause_chart
    pin_res = client.post(
        "/api/feedback",
        json={"intent": intent, "widget_id": "event_timeline", "action": "pin"},
    )
    hide_res = client.post(
        "/api/feedback",
        json={"intent": intent, "widget_id": "root_cause_chart", "action": "hide"},
    )
    assert pin_res.status_code == 200
    assert hide_res.status_code == 200

    # Re-morph and verify learned preferences reshaped the layout
    morphed = client.post(
        "/api/morph",
        json={
            "prompt": "Investigate today's failed transactions",
            "context": {"device": "desktop", "urgency": "normal", "accessibility": False},
        },
    ).json()
    widget_ids = [w["id"] for w in morphed["widgets"]]
    assert widget_ids[0] == "event_timeline"
    assert "root_cause_chart" not in widget_ids

    # Clear learned overrides
    reset_res = client.delete(f"/api/feedback/{intent}")
    assert reset_res.status_code == 200
    assert reset_res.json()["cleared_count"] >= 2


def test_gateway_failover_mutates_sqlite_and_resets_cleanly(client):
    # Confirm UPI starts degraded in seeded data
    before = client.get("/api/ops/dashboard").json()
    upi_before = next(g for g in before["gateway_health"] if g["gateway"] == "UPI")
    assert upi_before["status"] == "degraded"

    # Trigger failover action
    action = client.post(
        "/api/ops/actions/failover",
        json={"gateway": "UPI", "fallback_route": "NPCI-Backup-IN-South"},
    )
    assert action.status_code == 200
    assert action.json()["status"] == "ok"

    # Confirm UPI is now healthy
    after = client.get("/api/ops/dashboard").json()
    upi_after = next(g for g in after["gateway_health"] if g["gateway"] == "UPI")
    assert upi_after["status"] == "healthy"

    # Reset seed restores degraded state for demos
    reset = client.post("/api/ops/reset-seed")
    assert reset.status_code == 200
    restored = client.get("/api/ops/dashboard").json()
    upi_restored = next(g for g in restored["gateway_health"] if g["gateway"] == "UPI")
    assert upi_restored["status"] == "degraded"