# Continuum Developer Portal

> **Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform**  
> *Developer portal catalogues that stay accurate without manual upkeep.*  
> Reference: [Spotify Backstage](https://github.com/backstage/backstage) Component Model · Capstone Project (CLOUD-96)

---

## 1. Overview

In microservice-driven organizations, software catalogues (such as Spotify Backstage) serve as the single pane of glass for service ownership, dependencies, and on-call escalation. However, static YAML manifests decay silently over time:
* **Departed Owners:** 20–35% of engineers leave or transition teams within 6 months, leaving on-call pagers routed to departed personnel.
* **Ghost Services:** Decommissioned services whose runtime containers have been deleted persist in Git repositories as un-deregistered "ghost" entries.
* **Incident Escalation Delays:** On-call engineers waste critical MTTR consulting stale catalogue metadata.

**Continuum** is an autonomous, self-healing developer portal that replaces manual YAML upkeep with automated derivation, multi-signal runtime telemetry triangulation, and resilient degraded-mode circuit breaking.

---

## 2. Key Architecture & Capabilities

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                   Continuum React + TypeScript Frontend                     │
│    MetricsBar · CatalogueTable (Search/Filter) · EntityModal · AdminBar     │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP / REST (port 8000)
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                        FastAPI Core Backend Engine                          │
│     GET /health       GET /metrics       GET /entities      POST /ingest    │
└──────────────┬───────────────────────┬──────────────────────────┬───────────┘
               │                       │                          │
      ┌────────▼────────┐    ┌─────────▼─────────┐      ┌─────────▼─────────┐
      │  O2 Derivation  │    │  O3 Ghost Detector│      │   O4 Ownership    │
      │  YAML Parser &  │    │  Multi-Signal     │      │  Directory Client │
      │  Git Log Miner  │    │  Triangulation    │      │  3-Strike Circuit │
      │  Quality Gate   │    │  (Pods/QPS/Probe) │      │  Breaker & Cache  │
      └────────┬────────┘    └─────────┬─────────┘      └─────────┬─────────┘
               │                       │                          │
               └───────────────────────┼──────────────────────────┘
                                       │
                             ┌─────────▼─────────┐
                             │  SQLite Database  │
                             │  (cloud96.db)     │
                             └───────────────────┘
```

1. **O2 Reference Derivation Pipeline:** Automatically mines Kubernetes deployment manifests and Git commit history to discover service endpoints, tiers, images, and dominant authors—safely quarantining malformed YAMLs without pipeline crashes.
2. **O3 Multi-Signal Ghost Detector:** Triangulates live container discovery (pods = 0), ingress HTTP request volume (QPS = 0.0), and heartbeat probes with noise-suppression hysteresis to flag dead services.
3. **O4 Ownership & Directory Integration:** Continuously audits ownership validity against HR/LDAP directories. When an owner departs or transfers, the system marks the service `ORPHANED` and automatically recommends ranked successors based on Git commit frequency.
4. **Resilient Degraded Mode:** Features a 3-strike circuit breaker and TTL caching. If upstream directory systems fail, Continuum serves safe `UNKNOWN` fallback states and displays transparent operational warning banners with zero downtime.

---

## 3. Technology Stack

* **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons
* **Frontend Testing:** Vitest (JSDOM), Playwright Chromium (Headless E2E)
* **Backend:** Python 3.11+ / 3.14, FastAPI, SQLite / SQLAlchemy, Pydantic, Uvicorn
* **Backend Testing:** Pytest, Pytest-AsyncIO, Cluster Bootstrap Uncertainty Analysis
* **Runtime Envelope:** Pinned 1 vCPU, 512MB RAM budget, Monotonic Clock over HTTP sockets

---

## 4. UI Screenshots

| Main Catalogue Dashboard | Entity Inspection & Successor Reassignment |
|---|---|
| ![Main Catalogue](docs/screenshots/shot-01-main-catalogue.png) | ![Entity Modal](docs/screenshots/shot-02-entity-modal.png) |

| Degraded Mode & Circuit Breaker Warning | Operator & Admin Monitoring Controls |
|---|---|
| ![Degraded Banner](docs/screenshots/shot-03-degraded-banner.png) | ![Operator Controls](docs/screenshots/shot-04-operator-controls.png) |

---

## 5. Quickstart & Installation

### Prerequisites
* **Python 3.11+** (Tested on Python 3.11 and 3.14)
* **Node.js 18+** & **npm**

### Step 1: Install Backend Dependencies
```bash
pip install -r requirements.txt
# (or for hash-locked reproducible install: pip install --require-hashes -r requirements.lock)
```

### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

---

## 6. Running the Application

### 1. Start Backend API Server
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
* **API Base:** `http://localhost:8000`
* **Swagger API Documentation:** `http://localhost:8000/docs`
* **Health Endpoint:** `http://localhost:8000/health`

### 2. Start Frontend Web Portal
In a second terminal:
```bash
cd frontend
npm run dev
```
* **Web Portal:** Open `http://localhost:5173` in your browser.

---

## 7. Running the Test Suite

### Run Backend Core & Acceptance Benchmark Suite (20 Tests)
```bash
python -m pytest tests/test_leakage_guard.py backend/tests/unit/test_backend_core.py acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v
```

### Run Frontend Component Tests
```bash
cd frontend
npm test
cd ..
```

### Run Playwright End-to-End Suite & Capture Screenshots
```bash
python acceptance/kpi/run_e2e_screenshots.py
```

---

## 8. Documentation References

* [Operating Guide & Runbook](docs/operating-guide.md)
* [Demo Script](docs/demo-script.md)
* [Validation Report](acceptance/report/validation_report.md)
* [Final Technical Report](docs/final-report.md)
* [Traceability Matrix](docs/traceability.csv)
