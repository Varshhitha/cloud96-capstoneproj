"""
Pydantic schemas for CLOUD-96 API.
Every entity representation guarantees: staleness_state, confidence, and last_verified.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class EvidenceItem(BaseModel):
    signal_type: str
    observed_value: Any
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EntityResponse(BaseModel):
    id: str
    name: str
    namespace: str
    kind: str
    tier: str
    team: str | None
    owner_ref: str | None
    owner_status: str
    suggested_successor: str | None
    successor_reason: str | None
    lifecycle: str
    docs_url: str | None
    source_url: str | None
    first_seen: datetime
    last_seen: datetime
    last_verified: datetime
    staleness_state: str  # ACTIVE | STALE | UNKNOWN | ORPHANED
    confidence: float
    evidence_summary: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class IngestStatusResponse(BaseModel):
    status: str
    entities_derived: int
    quarantined_files: int
    checkpoint_id: int | None


class HealthStatus(BaseModel):
    status: str  # "healthy" | "degraded"
    mode: str    # "full-operational" | "degraded-directory-down" | "degraded-probes-down"
    database_connected: bool
    directory_connected: bool
    entities_count: int
    staleness_breakdown: dict[str, int]
    timestamp: datetime
