# Frontend Screenshots Register — CLOUD-96 Developer Portal

**Date:** 2026-11-22  
**Platform:** React 18 + Vite + TypeScript (separate SPA running on port 5173)  
**Artifact Format:** Standalone vector SVG wireframes (renderable in any browser or Markdown viewer) and live application views.

---

## 1. Visual Capture Inventory

| Screenshot ID | View / Component | Asset Link | Description |
|---|---|---|---|
| **SHOT-01** | **Main Catalogue View** | [shot-01-main-catalogue.svg](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/docs/screenshots/shot-01-main-catalogue.svg) | Real-time freshness status badges (`ACTIVE`, `STALE`, `ORPHANED`, `UNKNOWN`), global metric counters (60 total services, 45 active, 15 stale, 10 orphaned), and calibrated confidence percentages. |
| **SHOT-02** | **Entity Inspection Modal** | [shot-02-entity-modal.svg](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/docs/screenshots/shot-02-entity-modal.svg) | Modal view of `svc-checkout-02` showing departed owner warning, recommended successor (`bob@payments.org`), and multi-signal telemetry provenance (QPS, pods, heartbeats). Includes **"Fix Owner: Reassign to Successor"** action button. |
| **SHOT-03** | **Degraded Mode Banner** | [shot-03-degraded-banner.svg](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/docs/screenshots/shot-03-degraded-banner.svg) | Dynamic amber warning banner displayed across portal when upstream corporate directory or telemetry probes drop out (circuit breaker `OPEN`). |
| **SHOT-04** | **Operator Controls** | [shot-04-operator-controls.svg](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/docs/screenshots/shot-04-operator-controls.svg) | Role-based administrative controls allowing manual ingestion trigger, fault injection scenarios (directory blackout, telemetry drop), and system recovery. |

---

## 2. Playwright End-to-End Workflow

The automated Playwright test in [frontend/tests/e2e.spec.ts](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/frontend/tests/e2e.spec.ts) executes the following end-to-end operator journey:
1. **Operator Session:** Loads the portal and establishes the Operator role.
2. **Staleness Identification:** Filters the catalogue table by `ORPHANED` status.
3. **Entity Inspection:** Opens `svc-checkout-02` and reviews the telemetry evidence and git authorship share.
4. **Successor Remediation:** Triggers the 1-click **"Fix Owner: Reassign to Successor"** action, automatically updating ownership to the dominant active contributor.
