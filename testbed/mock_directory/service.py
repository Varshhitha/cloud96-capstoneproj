"""
Mock Directory Service (FastAPI) simulating an enterprise LDAP / HR system.
Features:
  - Users and Groups query endpoints
  - Fault injection controls: latency delay, 5xx rate, network blackout, timeout
  - Employee status: ACTIVE, DEPARTED, TRANSFERRED
"""
from __future__ import annotations

import asyncio
import json
import random
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Mock Directory Service (LDAP/HR)", version="1.0.0")

# In-memory directory state
_employees: dict[str, dict] = {}
_groups: dict[str, list[str]] = {}

# Fault injection state
_latency_ms: float = 0.0
_error_rate_5xx: float = 0.0
_blackout: bool = False


class DirectoryUser(BaseModel):
    emp_id: str
    name: str
    email: str
    department: str
    status: str  # ACTIVE, DEPARTED, TRANSFERRED
    role: str
    last_seen: str | None = None


class FaultConfig(BaseModel):
    latency_ms: float = 0.0
    error_rate_5xx: float = 0.0
    blackout: bool = False


def load_directory_data(export_path: str | Path):
    global _employees, _groups
    p = Path(export_path)
    if not p.exists():
        return
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    _employees = {e["email"]: e for e in data.get("employees", [])}
    _groups = {}
    for e in data.get("employees", []):
        dept = e["department"]
        _groups.setdefault(dept, []).append(e["email"])


@app.middleware("http")
async def apply_faults(request, call_next):
    if _blackout:
        raise HTTPException(status_code=503, detail="Directory service is experiencing a total network blackout")
    if _latency_ms > 0:
        await asyncio.sleep(_latency_ms / 1000.0)
    if _error_rate_5xx > 0 and random.random() < _error_rate_5xx:
        raise HTTPException(status_code=500, detail="Internal directory error injected for fault campaign")
    return await call_next(request)


@app.get("/users/{email}", response_model=DirectoryUser)
def get_user(email: str):
    if email not in _employees:
        raise HTTPException(status_code=404, detail=f"User {email} not found in directory")
    return _employees[email]


@app.get("/groups/{dept}/members")
def get_group_members(dept: str):
    if dept not in _groups:
        return {"department": dept, "members": []}
    return {"department": dept, "members": _groups[dept]}


@app.post("/admin/faults")
def configure_faults(cfg: FaultConfig):
    global _latency_ms, _error_rate_5xx, _blackout
    _latency_ms = cfg.latency_ms
    _error_rate_5xx = cfg.error_rate_5xx
    _blackout = cfg.blackout
    return {"status": "configured", "current_faults": cfg.dict()}


@app.post("/admin/reset")
def reset_faults():
    global _latency_ms, _error_rate_5xx, _blackout
    _latency_ms = 0.0
    _error_rate_5xx = 0.0
    _blackout = False
    return {"status": "reset", "blackout": False, "latency_ms": 0.0, "error_rate_5xx": 0.0}
