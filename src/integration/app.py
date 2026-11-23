"""
Integration layer — FastAPI service wrapping O2 + O3 detectors.
Supports degraded mode (O3 ML unavailable → fallback to O2 rules).
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Lazy imports so the app starts even if sklearn is unavailable (degraded mode)
_O3_AVAILABLE = True
try:
    from src.o3_design.detector import run_o3, O3Result
except ImportError:
    _O3_AVAILABLE = False

from src.o2_baseline.detector import run_baseline, BaselineResult

FIXTURE_DIR = Path(os.getenv("FIXTURE_DIR", "fixtures"))
CATALOGUE_PATH = FIXTURE_DIR / "service_catalogue.json"
HR_PATH = FIXTURE_DIR / "hr_directory.json"

app = FastAPI(
    title="Service Ownership & Staleness Detection System (SODS)",
    description="Flags departed owners and stale/retired services. Supports degraded mode.",
    version="1.0.0",
    contact={"name": "Mithin", "email": "mithin@example.ac.in"},
    license_info={"name": "MIT"},
)

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class HealthResponse(BaseModel):
    status: str
    mode: str
    o3_available: bool
    uptime_s: float


class FlagResponse(BaseModel):
    service_id: str
    reason: str
    severity: str
    source: str  # "o2" | "o3" | "both"
    confidence: Optional[float]


class ScanResponse(BaseModel):
    scan_timestamp: str
    mode: str
    flags: list[FlagResponse]
    kpi: dict
    latency_ms: float


_start_time = time.time()
_degraded_mode: bool = False   # toggled by fault injection endpoint


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health", response_model=HealthResponse, tags=["ops"])
def health():
    return HealthResponse(
        status="degraded" if _degraded_mode else "healthy",
        mode="degraded-o2-only" if _degraded_mode else "hybrid-o3+o2",
        o3_available=_O3_AVAILABLE and not _degraded_mode,
        uptime_s=round(time.time() - _start_time, 2),
    )


@app.post("/admin/inject-fault", tags=["ops"])
def inject_fault(fault_type: str = Query("ml_unavailable", description="Fault to inject")):
    """Fault injection endpoint for testing degraded mode."""
    global _degraded_mode
    if fault_type == "ml_unavailable":
        _degraded_mode = True
        return {"message": "Fault injected: ML layer disabled, running O2 rules only"}
    elif fault_type == "recover":
        _degraded_mode = False
        return {"message": "Recovery: ML layer re-enabled, running full O3 hybrid"}
    else:
        raise HTTPException(status_code=400, detail=f"Unknown fault type: {fault_type}")


@app.get("/scan", response_model=ScanResponse, tags=["scan"])
def scan(service_id: Optional[str] = Query(None, description="Scan single service (omit for all)")):
    """
    Run staleness/ownership scan.
    Uses O3 ML hybrid unless in degraded mode (falls back to O2 rules).
    """
    import json
    from datetime import datetime, timezone

    t0 = time.perf_counter()
    now = datetime.now(timezone.utc)

    flags: list[FlagResponse] = []
    kpi: dict = {}

    if _degraded_mode or not _O3_AVAILABLE:
        # Degraded mode: O2 rules only
        result: BaselineResult = run_baseline(str(CATALOGUE_PATH), str(HR_PATH), now)
        for f in result.owner_flags:
            if service_id and f.service_id != service_id:
                continue
            flags.append(FlagResponse(
                service_id=f.service_id,
                reason=f.reason,
                severity=f.severity,
                source="o2",
                confidence=None,
            ))
        for f in result.service_flags:
            if service_id and f.service_id != service_id:
                continue
            flags.append(FlagResponse(
                service_id=f.service_id,
                reason=f.reason,
                severity=f.severity,
                source="o2",
                confidence=None,
            ))
        kpi = {"precision": result.precision, "recall": result.recall, "f1": result.f1}
        mode = "degraded-o2-only"
    else:
        # Full mode: O3 ML hybrid
        o3: O3Result = run_o3(str(CATALOGUE_PATH), str(HR_PATH), now)
        for mf in o3.flags:
            if service_id and mf.service_id != service_id:
                continue
            flags.append(FlagResponse(
                service_id=mf.service_id,
                reason=f"ML score={mf.probability:.2f} (top features: {', '.join(mf.top_features)})",
                severity=mf.severity,
                source="o3",
                confidence=mf.probability,
            ))
        kpi = {"precision": o3.precision, "recall": o3.recall, "f1": o3.f1,
               "rule_only_f1": o3.rule_only_f1, "hybrid_f1": o3.hybrid_f1}
        mode = "hybrid-o3+o2"

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    return ScanResponse(
        scan_timestamp=now.isoformat(),
        mode=mode,
        flags=flags,
        kpi=kpi,
        latency_ms=latency_ms,
    )


@app.patch("/services/{service_id}/owner", tags=["catalogue"])
def change_owner(service_id: str, new_owner: str = Query(..., description="New owner email")):
    """Change a service owner and immediately re-scan."""
    import json
    catalogue_path = CATALOGUE_PATH
    with open(catalogue_path) as f:
        catalogue = json.load(f)

    for svc in catalogue["services"]:
        if svc["id"] == service_id:
            old_owners = svc.get("owners", [])
            svc["owners"] = [new_owner]
            with open(catalogue_path, "w") as f:
                json.dump(catalogue, f, indent=2)
            return {
                "service_id": service_id,
                "old_owners": old_owners,
                "new_owners": [new_owner],
                "message": "Owner updated. Run /scan to re-evaluate.",
            }

    raise HTTPException(status_code=404, detail=f"Service {service_id!r} not found")
