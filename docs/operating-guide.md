# Operating Guide — CLOUD-96 Developer Portal Catalogue

**System:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Version:** 2.0.0 · **Date:** 2026-11-22 · **Author:** Mithin  

---

## 1. Overview

CLOUD-96 is an automated, self-healing software catalogue engine that eliminates manual developer portal maintenance by continuously detecting its own staleness:

| Risk Class | Operational Problem | CLOUD-96 Automated Solution |
|---|---|---|
| **Departed Owner** | 20–35% of owners leave within 6 months; on-call alerts route to departed engineers. | **O4 Directory Checker:** Detects departure via HR/LDAP directory reconciliation and recommends ranked successors based on commit share. |
| **Ghost Service** | Decommissioned services whose pods are deleted persist in GitOps manifests. | **O3 Multi-Signal Triangulator:** Triangulates pod discovery (pods=0), ingress HTTP traffic (QPS=0.0), and heartbeat liveness with hysteresis. |
| **Malformed Manifests** | Unparseable YAML syntax errors crash naive ingest pipelines. | **O2 Derivation Quarantine:** Isolates invalid manifests into `quarantine_records` table while successfully ingesting valid services. |

---

## 2. Architecture & Component Interaction

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       React + Vite Frontend (port 5173)                     │
│    MetricsBar · CatalogueTable (Filter/Search) · EntityModal (Evidence)     │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP / REST
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                        FastAPI Backend (port 8000)                          │
│     GET /health       GET /metrics       GET /entities      POST /ingest    │
└──────────────┬───────────────────────┬──────────────────────────┬───────────┘
               │                       │                          │
      ┌────────▼────────┐    ┌─────────▼─────────┐      ┌─────────▼─────────┐
      │  O2 Derivation  │    │  O3 Multi-Signal  │      │   O4 Ownership    │
      │  YAML Parser &  │    │  Triangulation    │      │  Directory Client │
      │  Git Log Miner  │    │  (Ingress/Pods/   │      │  3-Strike Circuit │
      │  Quality Gate   │    │   Heartbeats)     │      │  Breaker & Cache  │
      └────────┬────────┘    └─────────┬─────────┘      └─────────┬─────────┘
               │                       │                          │
               └───────────────────────┼──────────────────────────┘
                                       │
                             ┌─────────▼─────────┐
                             │  SQLite Database  │
                             │  (cloud96.db)     │
                             │  - entities       │
                             │  - evidences      │
                             │  - checkpoints    │
                             │  - audit_events   │
                             │  - quarantines    │
                             └───────────────────┘
```

---

## 3. Installation & Setup

### Prerequisites
* **Python:** 3.11+ (tested on Python 3.11.9 and Python 3.14)
* **Node.js:** 18+ (tested on Node.js v20.14.0)
* **Operating System:** Windows, Linux, or macOS

### Step 1: Install Backend Dependencies
```bash
python -m pip install -r backend/requirements.txt
```

### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

---

## 4. Starting the Services

### Start Backend API Server
```bash
# From workspace root
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
API docs available at: `http://localhost:8000/docs` (Swagger UI) and `/openapi.json`.

### Start Frontend UI
```bash
# In a new terminal
cd frontend
npm run dev
```
Access the web portal at: `http://localhost:5173`.

---

## 5. REST API Reference

| Method | Endpoint | Description | Query / Body Parameters |
|---|---|---|---|
| `GET` | `/health` | Service health, version, circuit breaker state | None |
| `GET` | `/metrics` | Prometheus/JSON telemetry summary | None |
| `GET` | `/entities` | Paginated list of catalogue services | `limit`, `offset`, `staleness_state` |
| `GET` | `/entities/{id}` | Detailed entity with evidence trail | Path param: `id` |
| `POST` | `/ingest` | Trigger derivation & telemetry ingestion pass | Body: snapshot metadata |

---

## 6. Runbook: Degraded Mode & Recovery Procedures

### Scenario A: Directory Service Outage (Circuit Breaker Tripped)
* **Symptom:** Upstream LDAP/HR directory is unresponsive or timing out.
* **System Behavior:**
  1. Directory client records consecutive timeout failures.
  2. Upon reaching 3 consecutive failures, the **circuit breaker opens** (`client._circuit_open = True`).
  3. All owner verification calls bypass the network and query the in-memory TTL cache.
  4. If an owner is not present in cache, the system gracefully assigns `owner_status = UNKNOWN` with a diagnostic degraded-mode warning banner.
* **Recovery Procedure:**
  1. Verify network connectivity to directory host.
  2. The circuit breaker automatically probes connectivity after the cooldown window.
  3. Upon a successful response, the breaker transitions to `HALF-OPEN` and then `CLOSED`.
  4. Subsequent catalogue scans automatically re-verify owner status without system restarts.

### Scenario B: Telemetry Sensor Dropout (Partial Failure)
* **Symptom:** Runtime metrics collector fails midway through daily snapshot processing.
* **System Behavior:**
  1. Transactional checkpointing records completed ingest steps in `checkpoints` table.
  2. Ingest runner catches partial failure and avoids partial corrupt commits.
* **Recovery Procedure:**
  1. Re-run ingest for the snapshot day:
     ```bash
     python -m backend.app.workers.ingest_worker --snap-day <DAY>
     ```
  2. The worker inspects the last valid checkpoint hash and re-synchronizes missing entities idempotently.

---

## 7. Verification & Acceptance Testing

To execute the complete acceptance and negative testing suites:
```bash
python -m pytest tests/test_leakage_guard.py backend/tests/unit/test_backend_core.py acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v
```

All 19 automated tests must report `PASSED`.
