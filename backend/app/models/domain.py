"""
SQLAlchemy 2.0 Domain Models for CLOUD-96.
Models:
  - Entity: Central catalogue entry with staleness_state, confidence, last_verified
  - Person: Employee/user state
  - Team: Organizational group
  - Evidence: Timestamped provenance for every derived/inferred attribute
  - Checkpoint: Durable ingestion and reconciliation checkpoints (for idempotency & replay)
  - AuditEvent: Log of state transitions (ACTIVE -> STALE, owner changes)
  - QuarantineRecord: Bad/unparseable input records
"""
from __future__ import annotations

import enum
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from backend.app.db.session import Base


class StalenessState(str, enum.Enum):
    ACTIVE = "ACTIVE"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"
    ORPHANED = "ORPHANED"


class OwnerStatus(str, enum.Enum):
    VALID = "VALID"
    DEPARTED = "DEPARTED"
    TRANSFERRED = "TRANSFERRED"
    GROUP_EMPTY = "GROUP_EMPTY"
    UNKNOWN = "UNKNOWN"


class Entity(Base):
    __tablename__ = "entities"

    id = Column(String(64), primary_key=True, index=True)  # e.g. "svc-auth"
    name = Column(String(128), nullable=False)
    namespace = Column(String(64), default="default")
    kind = Column(String(32), default="service")
    tier = Column(String(16), default="TIER-3")
    team = Column(String(64), index=True)
    owner_ref = Column(String(128), index=True)  # primary owner email
    owner_status = Column(String(32), default=OwnerStatus.UNKNOWN.value)
    suggested_successor = Column(String(128), nullable=True)
    successor_reason = Column(Text, nullable=True)
    
    lifecycle = Column(String(32), default="production")
    docs_url = Column(String(256), nullable=True)
    source_url = Column(String(256), nullable=True)
    
    first_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_verified = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    staleness_state = Column(String(32), default=StalenessState.UNKNOWN.value, index=True)
    confidence = Column(Float, default=0.5)
    evidence_summary = Column(JSON, default=dict)

    evidences = relationship("EvidenceRecord", back_populates="entity", cascade="all, delete-orphan")


class EvidenceRecord(Base):
    __tablename__ = "evidences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(String(64), ForeignKey("entities.id"), index=True)
    signal_type = Column(String(64), nullable=False)  # "HEARTBEAT" | "INGRESS_TRAFFIC" | "GIT_COMMIT" | "DIRECTORY"
    observed_value = Column(JSON, nullable=False)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    entity = relationship("Entity", back_populates="evidences")


class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(64), nullable=False)
    snapshot_id = Column(String(64), nullable=False)
    content_hash = Column(String(64), nullable=False)
    records_processed = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint("source_name", "snapshot_id", "content_hash", name="uq_checkpoint_source_hash"),
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(String(64), index=True)
    event_type = Column(String(64), nullable=False)  # "STALENESS_TRANSITION", "OWNER_DEPARTURE", "RECOVERY"
    old_state = Column(String(64), nullable=True)
    new_state = Column(String(64), nullable=False)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class QuarantineRecord(Base):
    __tablename__ = "quarantine_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_file = Column(String(256), nullable=False)
    error_message = Column(Text, nullable=False)
    raw_content = Column(Text, nullable=True)
    quarantined_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
