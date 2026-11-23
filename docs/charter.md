# Project Charter: CLOUD-96
**Title:** Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Lead Engineer:** Mithin  
**Supervisor / Guide:** [Supervisor Name]  
**Target Completion:** Phase 9 (Complete Operable System)

---

## 1. Problem Context & Beneficiaries
Software catalogues like Spotify's Backstage provide an essential developer portal for microservice architectures. However, as organizations evolve, service metadata decays silently:
* Engineers depart or switch teams without updating `catalog-info.yaml` or CODEOWNERS.
* Services are decommissioned, abandoned, or retired from clusters without deregistration.
* Developers waste hours consulting stale metadata or attempting to reach departed owners.

**Primary Beneficiaries:**
1. **Software Developers & On-Call Engineers:** Gain trustworthy ownership and dependency routing during incidents.
2. **Platform & DevOps Teams:** Eliminate manual audits and prevent unmonitored "ghost" services from lingering in registries.
3. **Engineering Leadership:** Maintain continuous visibility into organizational technical debt and ownership gaps.

---

## 2. System Boundary
```
┌────────────────────────────────────────────────────────────────────────┐
│                        CLOUD-96 SYSTEM BOUNDARY                        │
│                                                                        │
│   ┌──────────────────────────────────────────────────────────────┐     │
│   │                 React + TypeScript Frontend                  │     │
│   │   (Catalogue View, Freshness Badges, Operator Dashboard)     │     │
│   └──────────────────────────────┬───────────────────────────────┘     │
│                                  │ HTTP / REST                         │
│   ┌──────────────────────────────▼───────────────────────────────┐     │
│   │                 FastAPI Backend Core Engine                  │     │
│   │                                                              │     │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  │     │
│   │  │  O2 Derivation │  │   O3 Staleness │  │  O4 Ownership  │  │     │
│   │  │    Pipeline    │  │ Ghost Detector │  │   Reconciler   │  │     │
│   │  └────────┬───────┘  └────────┬───────┘  └────────┬───────┘  │     │
│   │           │                   │                   │          │     │
│   │  ┌────────▼───────────────────▼───────────────────▼───────┐  │     │
│   │  │      SQLAlchemy 2 Relational Store + Audit Event Log   │  │     │
│   │  └────────────────────────────────────────────────────────┘  │     │
│   └──────────────────────────────▲───────────────────────────────┘     │
└──────────────────────────────────┼─────────────────────────────────────┘
                                   │ Ingestion / Telemetry
   ┌───────────────────────────────┴───────────────────────────────┐
   │                  EXTERNAL ENVIRONMENT SOURCES                 │
   │  • Git Repositories (CODEOWNERS, catalog-info.yaml, git logs) │
   │  • Infrastructure Manifests (Kubernetes Deployments, Ingress) │
   │  • Runtime Telemetry (Heartbeats, QPS Ingress, Pod Status)    │
   │  • Corporate Directory (LDAP / HR Employee State & Teams)     │
   └───────────────────────────────────────────────────────────────┘
```

---

## 3. Scope Declarations
* **In Scope:**
  * Automated catalogue derivation from raw manifests and git logs (O2).
  * Multi-signal discrepancy detection for ghost and stale services (O3).
  * Automated owner verification, successor suggestion, and degraded-mode operation (O4).
  * Standalone testbed generator, workload simulator, and fault injection suite.
  * Independent acceptance harness evaluating AC-1..4, KPI-1..6, and NT-1..5 on frozen data.
  * Interactive React + Vite frontend communicating strictly via REST.
* **Out of Scope (Explicitly Forbidden):**
  * Standalone Jupyter notebooks or script-only demos.
  * Incomplete dashboard-only mockups with hardcoded responses.
  * Production certification (SOC2/FedRAMP) or direct production cluster writeback.
