"""
Comprehensive unit and integration tests for backend core, derivation, staleness, and ownership.
"""
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.derivation.deriver import Deriver
from backend.app.staleness.detector import StaleServiceDetector, SignalObservation
from backend.app.ownership.checker import OwnershipChecker, DirectoryClient

client = TestClient(app)

DEV_MANIFESTS = Path("fixtures/dev/raw_manifests")
DEV_GITLOGS = Path("fixtures/dev/raw_git_logs")


def test_deriver_quarantines_malformed_yaml():
    """Verify that malformed deployment descriptors are quarantined and not crashed."""
    deriver = Deriver(DEV_MANIFESTS, DEV_GITLOGS)
    valid_entities, quarantines = deriver.derive()
    assert len(valid_entities) > 0
    # In dev fixtures with noise, ~8% of manifests are malformed
    assert len(quarantines) > 0
    assert all("source_file" in q for q in quarantines)


def test_staleness_detector_triangulates_ghost_services():
    """Verify O3 signal-based ghost detection when pods and ingress are 0."""
    detector = StaleServiceDetector()
    
    # 1. True ghost service
    ghost_obs = SignalObservation(
        heartbeat_ok=False,
        healthy_pods=0,
        ingress_qps=0.0,
        days_since_commit=120,
        tier="TIER-2",
    )
    result = detector.assess("svc-ghost-test", ghost_obs)
    assert result.state == "STALE"
    assert result.confidence >= 0.90
    assert len(result.reasons) >= 2

    # 2. Flapping heartbeat with live traffic (must NOT flag stale)
    flapping_obs = SignalObservation(
        heartbeat_ok=False,
        healthy_pods=2,
        ingress_qps=45.0,
        days_since_commit=20,
        tier="TIER-1",
    )
    flap_result = detector.assess("svc-flapping-test", flapping_obs)
    assert flap_result.state == "ACTIVE"


@pytest.mark.asyncio
async def test_ownership_checker_identifies_departed_and_suggests_successor():
    """Verify O4 ownership verification and successor suggestion."""
    mock_client = DirectoryClient()
    # Mock directory return
    mock_client._cache["departed.dev@example.org"] = (0.0, {
        "emp_id": "EMP-9999",
        "email": "departed.dev@example.org",
        "status": "DEPARTED",
        "departure_day": 45,
    })
    
    checker = OwnershipChecker(mock_client)
    res = await checker.verify_owner("departed.dev@example.org", "payments", ["active.dev@example.org"])
    assert res.status == "DEPARTED"
    assert res.suggested_successor is not None
    assert res.suggested_successor.candidate_email == "active.dev@example.org"


def test_backend_api_health_and_entities_flow():
    """Verify REST API flow for /health, /ingest, and /entities."""
    # Run ingestion
    ingest_resp = client.post("/ingest?day_index=150")
    assert ingest_resp.status_code == 200
    data = ingest_resp.json()
    assert data["status"] == "SUCCESS"
    assert data["entities_derived"] > 0

    # Query health
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    h_data = health_resp.json()
    assert h_data["database_connected"] is True
    assert h_data["entities_count"] > 0

    # Query entities
    entities_resp = client.get("/entities")
    assert entities_resp.status_code == 200
    entities = entities_resp.json()
    assert len(entities) > 0
    # Every entity must guarantee staleness_state, confidence, last_verified
    assert "staleness_state" in entities[0]
    assert "confidence" in entities[0]
    assert "last_verified" in entities[0]
