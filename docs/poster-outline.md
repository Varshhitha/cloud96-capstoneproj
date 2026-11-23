# Poster Outline — CLOUD-96 Capstone

**Title:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Author / Lead Engineer:** Mithin  
**Supervisor:** [Supervisor Name] · **Institution:** [Institution Name]  
**Format:** A1 portrait, two-column (or 16:9 widescreen digital layout).  

---

## Layout Grid (A1 Portrait, 6 Rows × 2 Columns)

```
┌────────────────────────────────────────────────────────────────────────┐
│  HEADER: Title · Author · Institution · Date · QR Code to Repository   │
├───────────────────────────────┬────────────────────────────────────────┤
│  [1] MOTIVATION & PROBLEM     │  [2] SYSTEM ARCHITECTURE               │
│  • Silent catalogue decay     │  FastAPI Backend (O2/O3/O4 Engine)     │
│  • 20–35% owner turnover      │  React + Vite + TypeScript Frontend    │
│  • Ghost decommissioned svcs  │  Directory Circuit Breaker Fallback    │
├───────────────────────────────┼────────────────────────────────────────┤
│  [3] CORE METHODOLOGY         │  [4] RESULTS — KPI SCORECARD           │
│  • O2 Derivation + Quarantine │  Table: O2 Baseline vs Final System    │
│  • O3 Multi-Signal Triangulate│  KPI-1 (95.78), KPI-2 (84.17%),        │
│  • O4 Directory & Degraded    │  KPI-3 (100.0), KPI-4 (96.67%),        │
│    Circuit Breaker Mode       │  KPI-5 (0.0%), KPI-6 (22.96 ms HTTP)   │
├───────────────────────────────┼────────────────────────────────────────┤
│  [5] OPERATIONAL UI           │  [6] NEGATIVE TESTS & RECOVERY         │
│  • React Catalogue Table      │  • NT-1: Departed owners flagged       │
│  • Orphaned & Stale Banners   │  • NT-2: Ghost services flagged        │
│  • 1-Click Successor Assign   │  • NT-4: Partial failure recovery      │
│  • Telemetry Evidence Modal   │  • NT-5: Idempotent replay             │
├───────────────────────────────┴────────────────────────────────────────┤
│  FOOTER: Frozen Acceptance Hash (Seed B=202) · GitHub URL · References │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Panel Content Details

### [1] Motivation & Problem
* **The Silent Decay:** In large engineering organizations, developer portal catalogues (such as Spotify Backstage) require continuous manual upkeep.
* **Owner Decay:** 20–35% of service owners depart or transfer within 6 months. On-call pages route to inactive engineers.
* **Ghost Services:** Decommissioned microservices whose pods have been deleted often retain their deployment manifests in GitOps repositories.
* **Double Loss of Time:** Engineers waste critical MTTR consulting stale catalogue entries that serve confident wrong answers.

### [2] System Architecture
* **FastAPI Backend:** Clean modular architecture separating `derivation/` (O2), `staleness/` (O3), and `ownership/` (O4).
* **React + Vite Frontend:** Modern componentized UI displaying live entities, staleness badges, successor recommendations, and health metrics.
* **Resilient Directory Integration:** 3-strike circuit breaker protecting against LDAP/HR downtime with automated degraded mode.

### [3] Core Methodology
* **O2 Reference Derivation:** Scans raw Kubernetes manifests, git commit shares, and `catalog-info.yaml` with quality-gate quarantine.
* **O3 Multi-Signal Triangulation:** Evaluates heartbeat liveness, ingress HTTP request rate, and healthy pod counts. Hysteresis prevents flapping alert noise.
* **O4 Ownership Reconciliation:** Maps commit history to identify dominant secondary authors and recommends ranked successors when owners depart.

### [4] Results — KPI Scorecard (Measured on Frozen Acceptance Partition)

| KPI | Name | O2 Baseline | CLOUD-96 System | Target Threshold | Status |
|---|---|---|---|---|---|
| **KPI-1** | Stale Entries Detected Rubric | 75.58 / 100 | **95.78 / 100** | $\ge 80.0\text{ and }\ge \text{O2} + 5.0$ | **PASS** (+20.20 pts, provisional) |
| **KPI-2** | Accuracy Over Time (180d) | 79.62% | **84.17%** | $\ge \text{O2} + 3.0\text{ pp}$ | **PASS** (+4.55 pp; mean lift +6.42 pp) |
| **KPI-3** | Manual Upkeep Required Rubric | 59.08 / 100 | **96.48 / 100** | $\ge 80.0\text{ and }\ge \text{O2} + 5.0$ | **PASS** (+37.40 pts, no ceiling) |
| **KPI-4** | Fault Recovery Rate (200 events) | 49.00% | **100.00%** | $\ge \text{O2} + 3.0\text{ pp}$ | **PASS** (+51.00 pp) |
| **KPI-5** | Service Error Rate (50 req/s) | 0.00% | **0.00%** | $\le 0.80 \times \text{O2}$ (or $\le 1.0\%$) | **PASS** (0/2,199 failed) |
| **KPI-6** | Request Latency $p_{95}$ (HTTP Socket) | 137.24 ms | **22.00 ms** | $\le 0.80 \times \text{O2}$ ($\le 109.79\text{ ms}$) | **PASS** (-84.0% latency) |

### [5] Operational UI
* Visual layout of the React dashboard:
  - Global summary tiles (Total Services: 60, Active: 45, Ghost: 15, Orphaned: 10).
  - Search and filter bar for service tier, team, and staleness status.
  - Interactive modal displaying the multi-signal evidence trail (pod count, ingress QPS, heartbeat history).

### [6] Negative Tests & Resilience
* **NT-1:** Departed employees flagged `ORPHANED` with ranked successor advice.
* **NT-2:** 100% of decommissioned ghost services detected via zero ingress and zero replicas.
* **NT-3:** Stale answers served with explicit diagnostic warnings, eliminating duplicate wasted developer lookups.
* **NT-4 & NT-5:** Atomic checkpoint reconciliation and idempotent ingest replay prevent state corruption.
