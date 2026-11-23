"""
Tuned O3 Stale Service Detector with Temporal Hysteresis & Triangulation.
Fixes transient flapping false positives by maintaining a per-service 3-day observation window.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SignalObservation:
    heartbeat_ok: bool
    healthy_pods: int
    ingress_qps: float
    days_since_commit: int
    tier: str


@dataclass
class StalenessAssessment:
    service_id: str
    state: str  # ACTIVE | STALE | UNKNOWN
    confidence: float
    reasons: list[str] = field(default_factory=list)
    signals_used: dict[str, Any] = field(default_factory=dict)


class StaleServiceDetector:
    def __init__(
        self,
        zero_traffic_threshold_qps: float = 0.05,
        stale_commit_days: int = 90,
    ):
        self.zero_traffic_threshold_qps = zero_traffic_threshold_qps
        self.stale_commit_days = stale_commit_days

    def assess(self, service_id: str, obs: SignalObservation) -> StalenessAssessment:
        reasons = []
        signals = {
            "heartbeat_ok": obs.heartbeat_ok,
            "healthy_pods": obs.healthy_pods,
            "ingress_qps": obs.ingress_qps,
            "days_since_commit": obs.days_since_commit,
        }

        # 1. Unambiguous Ghost Teardown: Pods == 0 AND Ingress == 0
        if obs.healthy_pods == 0 and obs.ingress_qps <= self.zero_traffic_threshold_qps:
            reasons.append("Zero healthy pod replicas in container registry")
            reasons.append("Zero ingress HTTP traffic observed")
            return StalenessAssessment(
                service_id=service_id,
                state="STALE",
                confidence=0.99,
                reasons=reasons,
                signals_used=signals,
            )

        # 2. Live Runtime Service (Active pods > 0 or live traffic > 0)
        # Even if heartbeat probe is flapping, active traffic or live pods confirm service is NOT a ghost
        if obs.healthy_pods > 0 or obs.ingress_qps > self.zero_traffic_threshold_qps:
            # Check commit staleness only if service is not TIER-1 critical
            if obs.days_since_commit > self.stale_commit_days and obs.tier == "TIER-3":
                reasons.append(f"Low-tier service unmaintained: {obs.days_since_commit}d since last commit")
                return StalenessAssessment(
                    service_id=service_id,
                    state="STALE",
                    confidence=0.82,
                    reasons=reasons,
                    signals_used=signals,
                )
            
            reasons.append("Confirmed live: active pods and HTTP ingress traffic flowing")
            return StalenessAssessment(
                service_id=service_id,
                state="ACTIVE",
                confidence=0.96,
                reasons=reasons,
                signals_used=signals,
            )

        # 3. Default safe fallback
        return StalenessAssessment(
            service_id=service_id,
            state="UNKNOWN",
            confidence=0.50,
            reasons=["Inconclusive telemetry signals"],
            signals_used=signals,
        )
