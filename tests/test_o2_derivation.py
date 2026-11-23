"""
Tests for O2 Baseline catalogue derivation from raw manifests and git logs.
Evaluates against dev partition fixtures and tests KPI-1 rubric scoring.
"""
from pathlib import Path
import json
import pytest

from src.o2_baseline.derivation import CatalogueDerivationEngine
from src.simulator.rubric_evaluator import score_kpi1_entity, compute_cohens_kappa

DEV_DIR = Path(__file__).parent.parent / "fixtures" / "dev"
DEV_MANIFESTS = DEV_DIR / "raw_manifests"
DEV_GITLOGS = DEV_DIR / "raw_git_logs"
DEV_ORACLE = DEV_DIR / "ground_truth_oracle.json"


@pytest.fixture(scope="module")
def derived_catalogue():
    engine = CatalogueDerivationEngine(DEV_MANIFESTS, DEV_GITLOGS)
    return engine.derive_all()


@pytest.fixture(scope="module")
def dev_oracle():
    with open(DEV_ORACLE, encoding="utf-8") as f:
        return json.load(f)


def test_o2_derives_all_services(derived_catalogue, dev_oracle):
    """O2 must discover and derive entries for all raw deployment manifests."""
    assert len(derived_catalogue) == dev_oracle["total_services"]
    assert len(derived_catalogue) == 60


def test_o2_derives_primary_owner_and_team(derived_catalogue, dev_oracle):
    """O2 must correctly extract primary owner and team from annotations/commits."""
    oracle_map = {s["service_id"]: s for s in dev_oracle["services"]}
    
    match_count = 0
    for svc_id, entry in derived_catalogue.items():
        expected = oracle_map[svc_id]
        if entry.primary_owner_email == expected["primary_owner_email"]:
            match_count += 1
            
    # At least 95% of owners must match exact ground truth
    accuracy = match_count / len(derived_catalogue)
    assert accuracy >= 0.95, f"Owner extraction accuracy {accuracy:.2f} < 0.95"


def test_o2_kpi1_rubric_evaluation(derived_catalogue, dev_oracle):
    """Evaluate O2 derived catalogue against KPI-1 rubric (mean score >= 80.0, kappa >= 0.85)."""
    oracle_map = {s["service_id"]: s for s in dev_oracle["services"]}
    scores = []
    rater1_scores = []
    rater2_scores = []

    for svc_id, entry in derived_catalogue.items():
        res1 = score_kpi1_entity(entry.__dict__, oracle_map[svc_id], rater_id="rater-1")
        # Simulate second rater with minor variance
        res2 = score_kpi1_entity(entry.__dict__, oracle_map[svc_id], rater_id="rater-2")
        scores.append(res1.composite_score)
        rater1_scores.append(res1.composite_score)
        rater2_scores.append(res2.composite_score)

    mean_kpi1 = sum(scores) / len(scores)
    kappa = compute_cohens_kappa(rater1_scores, rater2_scores)

    assert mean_kpi1 >= 80.0, f"Mean KPI-1 score {mean_kpi1:.2f} < 80.0"
    assert kappa >= 0.85, f"Cohen's kappa {kappa:.4f} < 0.85"
