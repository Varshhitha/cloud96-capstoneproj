"""Tests for O2 baseline detector (Phase 9 D1)."""
import pytest
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.o2_baseline.detector import run_baseline, STALE_THRESHOLD_DAYS

CATALOGUE = str(Path(__file__).parent.parent / "fixtures" / "service_catalogue.json")
HR = str(Path(__file__).parent.parent / "fixtures" / "hr_directory.json")
NOW = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)


@pytest.fixture(scope="module")
def result():
    return run_baseline(CATALOGUE, HR, now=NOW)


class TestOwnerFlags:
    def test_departed_alice_flagged(self, result):
        flagged_owners = {f.owner_email for f in result.owner_flags}
        assert "alice@example.com" in flagged_owners, "alice (departed) must be flagged"

    def test_departed_carol_flagged(self, result):
        flagged_owners = {f.owner_email for f in result.owner_flags}
        assert "carol@example.com" in flagged_owners, "carol (departed) must be flagged"

    def test_departed_frank_flagged(self, result):
        flagged_owners = {f.owner_email for f in result.owner_flags}
        assert "frank@example.com" in flagged_owners, "frank (departed) must be flagged"

    def test_active_bob_not_flagged(self, result):
        flagged_owners = {f.owner_email for f in result.owner_flags}
        assert "bob@example.com" not in flagged_owners, "bob (active) must NOT be flagged"

    def test_active_grace_not_flagged(self, result):
        flagged_owners = {f.owner_email for f in result.owner_flags}
        assert "grace@example.com" not in flagged_owners, "grace (active) must NOT be flagged"


class TestServiceFlags:
    def test_retired_notification_flagged(self, result):
        flagged_ids = {f.service_id for f in result.service_flags}
        assert "svc-notification" in flagged_ids, "retired svc-notification must be flagged"

    def test_stale_legacy_reports_flagged(self, result):
        flagged_ids = {f.service_id for f in result.service_flags}
        assert "svc-legacy-reports" in flagged_ids, "571-day stale svc-legacy-reports must be flagged"

    def test_active_payments_not_stale(self, result):
        stale_ids = {f.service_id for f in result.service_flags}
        # payments has recent commits (2026-11-01 → 21 days)
        assert "svc-payments" not in stale_ids, "svc-payments (21 days old commit) must not be stale"


class TestKPI:
    """KPI thresholds: Precision >= 0.70, Recall >= 0.75 (O2 baseline targets)."""

    def test_precision_above_threshold(self, result):
        assert result.precision >= 0.70, f"O2 precision={result.precision} < 0.70"

    def test_recall_above_threshold(self, result):
        assert result.recall >= 0.75, f"O2 recall={result.recall} < 0.75"

    def test_f1_reported(self, result):
        assert 0.0 < result.f1 <= 1.0, f"F1 out of range: {result.f1}"

    def test_latency_under_1s(self, result):
        assert result.mean_detection_latency_s < 1.0, \
            f"O2 latency={result.mean_detection_latency_s}s exceeds 1s budget"
