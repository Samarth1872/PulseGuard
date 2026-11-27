"""Comprehensive integration tests for PulseWatch FastAPI backend."""

from datetime import datetime, timedelta, timezone
import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_pulsewatch.db"
os.environ["TELEGRAM_BOT_TOKEN"] = ""

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)


def register_and_get_headers(email: str, name: str = "Test Patient") -> dict:
    resp = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "StrongPassword123!",
            "full_name": name,
            "preferred_language": "en",
        },
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_register_login_logout_flow():
    headers = register_and_get_headers("asha@example.com", "Asha Rao")

    me = client.get("/api/patient/profile", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "asha@example.com"

    # Logout revokes token
    out = client.post("/api/auth/logout", headers=headers)
    assert out.status_code == 200
    assert client.get("/api/patient/profile", headers=headers).status_code == 401

    # Login issues new valid token
    login = client.post(
        "/api/auth/login",
        json={"email": "asha@example.com", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    new_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    assert client.get("/api/patient/profile", headers=new_headers).status_code == 200


def test_patient_isolation_and_no_fake_metrics():
    h1 = register_and_get_headers("p1@example.com", "Patient One")
    h2 = register_and_get_headers("p2@example.com", "Patient Two")

    # Patient 1 has no data -> latest must honestly report available=False
    latest = client.get("/api/health/latest", headers=h1)
    assert latest.status_code == 200
    data = latest.json()
    assert data["heart_rate"]["available"] is False
    assert data["steps_today"]["available"] is False
    assert data["sleep_last"]["available"] is False
    assert data["spo2"]["available"] is False

    # Patient 1 adds a calendar event; Patient 2 cannot update or delete it
    ev = client.post(
        "/api/calendar",
        headers=h1,
        json={
            "event_type": "medication",
            "title": "Evening Check",
            "start_at": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert ev.status_code == 201
    ev_id = ev.json()["id"]

    assert client.delete(f"/api/calendar/{ev_id}", headers=h2).status_code == 404
    assert client.get("/api/calendar", headers=h2).json() == []


def test_health_ingest_dedup_validation_baseline_and_alerts():
    headers = register_and_get_headers("hr@example.com", "Kiran")
    now = datetime.now(timezone.utc)

    # Ingest 8 days of real HR + steps, plus 1 invalid HR and 1 duplicate
    records = []
    for d in range(8):
        ts = (now - timedelta(days=d, hours=1)).isoformat()
        records.append(
            {
                "metric_type": "heart_rate",
                "value": 72 + (d % 4),
                "unit": "bpm",
                "recorded_at": ts,
                "source_package": "com.google.android.apps.fitness",
                "external_record_id": f"hr-day-{d}",
            }
        )
        records.append(
            {
                "metric_type": "steps",
                "value": 4500 + d * 100,
                "unit": "steps",
                "recorded_at": ts,
                "source_package": "com.google.android.apps.fitness",
                "external_record_id": f"steps-day-{d}",
            }
        )

    # Invalid HR (out of range)
    records.append(
        {
            "metric_type": "heart_rate",
            "value": 500,
            "unit": "bpm",
            "recorded_at": now.isoformat(),
            "source_package": "com.google.android.apps.fitness",
            "external_record_id": "invalid-hr",
        }
    )

    resp = client.post("/api/health/ingest", headers=headers, json={"records": records})
    assert resp.status_code == 200, resp.text
    res = resp.json()
    assert res["records_inserted"] == 16
    assert res["records_rejected"] == 1

    # Re-send same batch -> deduplicated
    resp2 = client.post("/api/health/ingest", headers=headers, json={"records": records[:2]})
    assert resp2.status_code == 200
    assert resp2.json()["records_deduplicated"] == 2
    assert resp2.json()["records_inserted"] == 0

    # Baseline should now be ready (>= 7 days)
    base = client.get("/api/baseline", headers=headers)
    assert base.status_code == 200
    assert base.json()["status"] == "ready"
    assert base.json()["days_collected"] >= 7

    # Set clinician high HR threshold = 100 and send 3 elevated HR readings
    client.put(
        "/api/conditions/profile",
        headers=headers,
        json={"has_heart_condition": True, "clinician_hr_high_bpm": 100},
    )
    elevated_batch = [
        {
            "metric_type": "heart_rate",
            "value": 122 + i,
            "unit": "bpm",
            "recorded_at": (now - timedelta(minutes=10 - i)).isoformat(),
            "source_package": "com.google.android.apps.fitness",
            "external_record_id": f"elevated-{i}",
        }
        for i in range(3)
    ]
    ingest_hi = client.post("/api/health/ingest", headers=headers, json={"records": elevated_batch})
    assert ingest_hi.status_code == 200
    assert ingest_hi.json()["alerts_triggered"] >= 1

    alerts = client.get("/api/alerts", headers=headers).json()
    assert any(a["alert_type"] == "elevated_heart_rate" for a in alerts)


def test_simulation_isolated_from_real_metrics_and_sos():
    headers = register_and_get_headers("sim@example.com", "Meera")

    sim = client.post(
        "/api/integrations/simulation",
        headers=headers,
        json={"simulated_hr": 135, "wearing_status": "wearing", "sos_pressed": False},
    )
    assert sim.status_code == 201
    assert sim.json()["is_simulated"] is True
    assert sim.json()["led_state"] == "red"

    # Real latest metrics must still be unavailable!
    latest = client.get("/api/health/latest", headers=headers).json()
    assert latest["heart_rate"]["available"] is False

    # SOS event records cleanly and honestly reports Telegram not configured
    sos = client.post("/api/emergency/sos", headers=headers, json={"note": "Need help"})
    assert sos.status_code == 201
    assert sos.json()["telegram_sent"] is False
