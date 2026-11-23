"""Integration tests: O2 + O3 + FastAPI endpoints (Phase 9 D1)."""
import pytest
from pathlib import Path
from datetime import datetime, timezone
import sys
import json

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestO2O3Integration:
    """O3 flags must be a superset or improvement on O2 flags."""

    def test_o3_detects_all_o2_high_severity(self):
        from src.o2_baseline.detector import run_baseline
        from src.o3_design.detector import run_o3

        now = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)
        catalogue = "fixtures/service_catalogue.json"
        hr = "fixtures/hr_directory.json"

        o2 = run_baseline(catalogue, hr, now=now)
        o3 = run_o3(catalogue, hr, now=now)

        o2_high = {f.service_id for f in o2.owner_flags if f.severity == "HIGH"} | \
                  {f.service_id for f in o2.service_flags if f.severity == "HIGH"}
        o3_flagged = {f.service_id for f in o3.flags}

        missed = o2_high - o3_flagged
        assert len(missed) == 0, f"O3 missed O2 HIGH-severity items: {missed}"

    def test_o3_f1_exceeds_o2(self):
        from src.o2_baseline.detector import run_baseline
        from src.o3_design.detector import run_o3

        now = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)
        catalogue = "fixtures/service_catalogue.json"
        hr = "fixtures/hr_directory.json"

        o2 = run_baseline(catalogue, hr, now=now)
        o3 = run_o3(catalogue, hr, now=now)

        assert o3.f1 >= o2.f1, \
            f"O3 F1={o3.f1} must be >= O2 F1={o2.f1}"


class TestFixtures:
    """Fixture integrity checks."""

    def test_catalogue_has_ground_truth(self):
        with open("fixtures/service_catalogue.json") as f:
            cat = json.load(f)
        for svc in cat["services"]:
            assert "ground_truth_label" in svc, f"{svc['id']} missing ground_truth_label"

    def test_hr_all_have_status(self):
        with open("fixtures/hr_directory.json") as f:
            hr = json.load(f)
        for emp in hr["employees"]:
            assert emp["status"] in ("active", "departed"), \
                f"{emp['email']} has invalid status {emp['status']!r}"


class TestDegradedMode:
    """When O3 is unavailable, O2 rules still produce valid output."""

    def test_o2_produces_flags_standalone(self):
        from src.o2_baseline.detector import run_baseline
        now = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)
        result = run_baseline("fixtures/service_catalogue.json", "fixtures/hr_directory.json", now=now)
        total_flags = len(result.owner_flags) + len(result.service_flags)
        assert total_flags >= 1, "O2 degraded mode must still produce flags"

    def test_o2_latency_under_500ms(self):
        from src.o2_baseline.detector import run_baseline
        now = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)
        result = run_baseline("fixtures/service_catalogue.json", "fixtures/hr_directory.json", now=now)
        assert result.mean_detection_latency_s < 0.5, \
            f"O2 latency={result.mean_detection_latency_s}s exceeds 500ms in degraded mode"
