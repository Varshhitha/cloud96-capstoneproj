"""
O2 Baseline — Rule-based service ownership & staleness detector.

Heuristics:
  • Owner flagged "departed" if their email domain is inactive in HR fixture.
  • Service flagged "stale" if last_commit_date > STALE_THRESHOLD_DAYS old.
  • Service flagged "retired" if status == 'retired' in catalogue.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional


STALE_THRESHOLD_DAYS: int = 90
SEED: int = 42


@dataclass
class OwnerFlag:
    service_id: str
    owner_email: str
    reason: str
    severity: str  # "HIGH" | "MEDIUM" | "LOW"


@dataclass
class ServiceFlag:
    service_id: str
    reason: str
    days_since_commit: Optional[int]
    severity: str


@dataclass
class BaselineResult:
    owner_flags: list[OwnerFlag] = field(default_factory=list)
    service_flags: list[ServiceFlag] = field(default_factory=list)
    precision: float = 0.0
    recall: float = 0.0
    f1: float = 0.0
    mean_detection_latency_s: float = 0.0


def load_fixture(path: str | Path) -> dict:
    with open(path) as f:
        return json.load(f)


def run_baseline(catalogue_path: str, hr_path: str, now: Optional[datetime] = None) -> BaselineResult:
    """
    Rule-based O2 baseline evaluation.

    Args:
        catalogue_path: Path to fixtures/service_catalogue.json
        hr_path:        Path to fixtures/hr_directory.json
        now:            Reference datetime (default: UTC now). Fixed for reproducibility.

    Returns:
        BaselineResult with flags and KPI metrics.
    """
    if now is None:
        now = datetime(2026, 11, 22, 0, 0, 0, tzinfo=timezone.utc)

    catalogue = load_fixture(catalogue_path)
    hr = load_fixture(hr_path)

    departed_emails: set[str] = {
        e["email"] for e in hr["employees"] if e.get("status") == "departed"
    }

    result = BaselineResult()
    import time
    t0 = time.perf_counter()

    for svc in catalogue["services"]:
        # --- Owner check ---
        for owner_email in svc.get("owners", []):
            if owner_email in departed_emails:
                result.owner_flags.append(OwnerFlag(
                    service_id=svc["id"],
                    owner_email=owner_email,
                    reason="Owner departed per HR directory",
                    severity="HIGH",
                ))

        # --- Staleness check ---
        last_commit_str = svc.get("last_commit_date")
        if last_commit_str:
            last_commit = datetime.fromisoformat(last_commit_str).replace(tzinfo=timezone.utc)
            delta = (now - last_commit).days
            if delta > STALE_THRESHOLD_DAYS:
                result.service_flags.append(ServiceFlag(
                    service_id=svc["id"],
                    reason=f"No commit in {delta} days (threshold={STALE_THRESHOLD_DAYS})",
                    days_since_commit=delta,
                    severity="HIGH" if delta > 180 else "MEDIUM",
                ))

        # --- Retired check ---
        if svc.get("status") == "retired":
            result.service_flags.append(ServiceFlag(
                service_id=svc["id"],
                reason="Service marked retired in catalogue",
                days_since_commit=None,
                severity="HIGH",
            ))

    elapsed = time.perf_counter() - t0
    result.mean_detection_latency_s = elapsed

    # KPI computation (against fixture ground-truth labels)
    result.precision, result.recall, result.f1 = _compute_kpi(
        catalogue, result.owner_flags, result.service_flags
    )
    return result


def _compute_kpi(
    catalogue: dict,
    owner_flags: list[OwnerFlag],
    service_flags: list[ServiceFlag],
) -> tuple[float, float, float]:
    """Compare flags against ground-truth labels embedded in fixture."""
    true_positives = 0
    false_positives = 0
    false_negatives = 0

    labelled: dict[str, dict] = {s["id"]: s for s in catalogue["services"]}
    flagged_ids = {f.service_id for f in owner_flags} | {f.service_id for f in service_flags}

    for svc_id, svc in labelled.items():
        is_truly_problematic = svc.get("ground_truth_label", False)
        is_flagged = svc_id in flagged_ids
        if is_truly_problematic and is_flagged:
            true_positives += 1
        elif not is_truly_problematic and is_flagged:
            false_positives += 1
        elif is_truly_problematic and not is_flagged:
            false_negatives += 1

    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0.0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return round(precision, 4), round(recall, 4), round(f1, 4)
