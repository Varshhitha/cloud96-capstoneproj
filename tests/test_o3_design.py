"""Tests for O3 ML design and ablation (Phase 9 D1)."""
import pytest
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.o3_design.detector import run_o3

CATALOGUE = str(Path(__file__).parent.parent / "fixtures" / "service_catalogue.json")
HR = str(Path(__file__).parent.parent / "fixtures" / "hr_directory.json")
NOW = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)


@pytest.fixture(scope="module")
def result():
    return run_o3(CATALOGUE, HR, now=NOW)


class TestMLFlags:
    def test_flags_generated(self, result):
        assert len(result.flags) > 0, "O3 must generate at least one flag"

    def test_flags_have_probabilities(self, result):
        for f in result.flags:
            assert 0.0 <= f.probability <= 1.0, f"probability out of range: {f.probability}"

    def test_flags_have_top_features(self, result):
        for f in result.flags:
            assert len(f.top_features) > 0, "flags must have top_features"


class TestAblation:
    """O3 must outperform O2 (rule-only) in F1 score."""

    def test_hybrid_beats_rule_only(self, result):
        assert result.hybrid_f1 > result.rule_only_f1, \
            f"hybrid_f1={result.hybrid_f1} must > rule_only_f1={result.rule_only_f1}"

    def test_ml_only_beats_rule_only(self, result):
        assert result.ml_only_f1 > result.rule_only_f1, \
            f"ml_only_f1={result.ml_only_f1} must > rule_only_f1={result.rule_only_f1}"


class TestKPI:
    """KPI thresholds: Precision >= 0.80, Recall >= 0.80 (O3 design targets)."""

    def test_precision_above_threshold(self, result):
        assert result.precision >= 0.80, f"O3 precision={result.precision} < 0.80"

    def test_recall_above_threshold(self, result):
        assert result.recall >= 0.80, f"O3 recall={result.recall} < 0.80"

    def test_f1_above_baseline(self, result):
        # O3 must improve over O2 (baseline ≈ 0.72 F1)
        assert result.f1 > 0.72, f"O3 f1={result.f1} must > 0.72 (O2 baseline)"

    def test_latency_reasonable(self, result):
        assert result.mean_detection_latency_s < 30.0, \
            f"O3 training+inference latency={result.mean_detection_latency_s}s exceeds 30s"
