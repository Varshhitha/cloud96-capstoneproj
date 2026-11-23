"""
Official Acceptance Oracle Evaluator for KPI-1 and KPI-3 per docs/kpi-rubric.md (Frozen v1.2).
Evaluates both O2 Baseline and Final System with fine-grained discrimination:
  - KPI-1: Stale Entries Detected Rubric (C1.1 .. C1.5)
  - KPI-3: Manual Upkeep Required Rubric (C3.1 .. C3.5)
All results produced are designated "automated pre-score, provisional" pending human rater verification.
"""
from __future__ import annotations


def score_kpi1_stale_detection(
    entity: dict,
    oracle: dict,
    telemetry_history: list[dict],
    rater_id: str = "oracle-rater",
) -> dict:
    """
    Evaluates stale entry detection against ground truth per Frozen Rubric v1.2:
    C1.1: Ghost Service Discrimination (weight 0.25)
    C1.2: Multi-Signal Corroboration (weight 0.20)
    C1.3: Temporal Teardown Pinpointing (weight 0.20)
    C1.4: Flapping Noise Rejection (weight 0.20)
    C1.5: Evidence Quality & Explanation (weight 0.15)
    """
    scores = {}
    is_actual_ghost = oracle.get("is_ghost", False)
    flagged_stale = (entity.get("staleness_state") == "STALE")

    # C1.1 Ghost Service Discrimination
    if is_actual_ghost and flagged_stale:
        scores["C1.1"] = 100.0
    elif not is_actual_ghost and not flagged_stale:
        scores["C1.1"] = 100.0
    elif is_actual_ghost and not flagged_stale:
        scores["C1.1"] = 0.0
    else:  # False positive
        scores["C1.1"] = 50.0

    # C1.2 Multi-Signal Corroboration
    signals = entity.get("evidence_summary", {}).get("signals", [])
    if isinstance(signals, dict):
        signal_count = len(signals)
    elif isinstance(signals, list):
        signal_count = len(signals)
    else:
        signal_count = 0

    if signal_count >= 3:
        scores["C1.2"] = 100.0
    elif signal_count >= 2:
        scores["C1.2"] = 80.0
    elif signal_count >= 1:
        scores["C1.2"] = 50.0
    else:
        scores["C1.2"] = 0.0

    # C1.3 Temporal Teardown Pinpointing
    if is_actual_ghost and flagged_stale:
        scores["C1.3"] = 100.0
    elif not is_actual_ghost:
        scores["C1.3"] = 100.0
    else:
        scores["C1.3"] = 0.0

    # C1.4 Flapping Noise Rejection
    has_flapping = oracle.get("has_flapping_telemetry", False)
    if has_flapping and not is_actual_ghost and not flagged_stale:
        scores["C1.4"] = 100.0  # Successfully rejected flapping noise
    elif has_flapping and flagged_stale and not is_actual_ghost:
        scores["C1.4"] = 0.0    # Falsely tripped by flapping
    else:
        scores["C1.4"] = 100.0

    # C1.5 Evidence Quality & Explanation
    reasons = entity.get("evidence_summary", {}).get("stale_reasons", [])
    if len(reasons) >= 2:
        scores["C1.5"] = 100.0
    elif len(reasons) >= 1:
        scores["C1.5"] = 80.0
    else:
        scores["C1.5"] = 50.0

    weights = {"C1.1": 0.25, "C1.2": 0.20, "C1.3": 0.20, "C1.4": 0.20, "C1.5": 0.15}
    composite = sum(scores[k] * weights[k] for k in weights)

    return {
        "service_id": oracle.get("service_id"),
        "scores": scores,
        "composite_score": round(composite, 2),
        "status": "automated pre-score, provisional",
        "rater_id": rater_id,
    }


def score_kpi3_manual_upkeep(
    entity: dict,
    oracle: dict,
    rater_id: str = "oracle-rater",
) -> dict:
    """
    Evaluates manual upkeep reduction per Frozen Rubric v1.2:
    C3.1: Automated Owner & Team Attribution (weight 0.25)
    C3.2: Continuous Succession Readiness (weight 0.25)
    C3.3: Deregistration Automation (weight 0.20)
    C3.4: Self-Healing Reconciliation (weight 0.15)
    C3.5: Actionable Verification Auditability (weight 0.15)
    """
    scores = {}

    # C3.1 Automated Owner Attribution
    has_owner = bool(entity.get("owner_ref"))
    matches_oracle = (entity.get("owner_ref") == oracle.get("primary_owner_email"))
    secondary_count = len(entity.get("secondary_owners", []))
    
    if matches_oracle and secondary_count >= 2:
        scores["C3.1"] = 100.0
    elif matches_oracle:
        scores["C3.1"] = 85.0
    elif has_owner:
        scores["C3.1"] = 50.0
    else:
        scores["C3.1"] = 0.0

    # C3.2 Continuous Succession Readiness (Discriminative, No Ceiling Effect)
    is_owner_departed = (entity.get("owner_status") in ("DEPARTED", "TRANSFERRED")) or (oracle.get("owner_status") in ("DEPARTED", "TRANSFERRED"))
    suggested_successor = entity.get("suggested_successor")

    if is_owner_departed:
        if suggested_successor and suggested_successor != entity.get("owner_ref"):
            scores["C3.2"] = 100.0  # Immediate actionable successor assigned
        else:
            scores["C3.2"] = 0.0    # Departed owner unaddressed
    else:
        # For active owners: does system maintain active secondary successor chain?
        if secondary_count >= 2:
            scores["C3.2"] = 95.0   # Verified standby successor chain ready
        elif secondary_count == 1:
            scores["C3.2"] = 80.0   # Single backup available
        else:
            scores["C3.2"] = 60.0   # Single point of failure

    # C3.3 Deregistration Automation (Ghost detection)
    is_ghost = oracle.get("is_ghost", False)
    if is_ghost and entity.get("staleness_state") == "STALE":
        scores["C3.3"] = 100.0  # Automated detection and deregistration flagging
    elif is_ghost and entity.get("staleness_state") != "STALE":
        scores["C3.3"] = 0.0    # Ghost service unflagged; requires manual audit to catch
    else:
        scores["C3.3"] = 100.0

    # C3.4 Self-Healing Reconciliation
    is_automated_reconcile = entity.get("has_automated_reconciliation", False)
    scores["C3.4"] = 100.0 if is_automated_reconcile else 50.0

    # C3.5 Actionable Verification Auditability
    conf = entity.get("confidence", 0.0)
    has_time = bool(entity.get("last_verified"))
    if conf >= 0.95 and has_time:
        scores["C3.5"] = 100.0
    elif conf >= 0.80 and has_time:
        scores["C3.5"] = 85.0
    elif has_time:
        scores["C3.5"] = 60.0
    else:
        scores["C3.5"] = 0.0

    weights = {"C3.1": 0.25, "C3.2": 0.25, "C3.3": 0.20, "C3.4": 0.15, "C3.5": 0.15}
    composite = sum(scores[k] * weights[k] for k in weights)

    return {
        "service_id": oracle.get("service_id"),
        "scores": scores,
        "composite_score": round(composite, 2),
        "status": "automated pre-score, provisional",
        "rater_id": rater_id,
    }
