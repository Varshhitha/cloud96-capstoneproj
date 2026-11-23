# Gap Audit: Repository vs. CLOUD-96 Specification (Prompt 0 Requirements)

**Date:** 2026-11-22  
**Auditor:** Automated Capstone Audit System  
**Repository:** `c:\Users\LENOVO\Documents\Mithin Capstone`  
**Verdict:** **SUBSTANTIAL ARCHITECTURAL & METHODOLOGICAL GAPS FOUND (REVENUE/EVALUATION MISALIGNMENT)**

---

## Executive Summary

An audit of the repository against the **CLOUD-96 Specification** reveals that while a functional prototype was implemented to satisfy the surface-level deliverables D1–D7, the core mechanics of **O2 (Catalogue Derivation)** and **O3 (Ghost/Non-Existent Service Detection)**, the **KPI definitions**, **data leakage mitigations**, **temporal testbed**, and **frontend** deviate fundamentally from the CLOUD-96 requirements.

---

## 1. Deep-Dive Answers to Specific Auditor Questions

### 1.1 Is O2 a catalogue-entry DERIVATION from infra + repo sources?
* **Verdict:** **NO. O2 IS CURRENTLY MISLABELLED.**
* **Evidence:** In `src/o2_baseline/detector.py`:
  * O2 currently reads directly from an already fully formed `fixtures/service_catalogue.json` and `fixtures/hr_directory.json`.
  * It performs simple threshold checks (`delta > STALE_THRESHOLD_DAYS` and `status == "retired"`).
  * **CLOUD-96 Requirement:** O2 must be a *derivation engine* that automatically constructs or populates catalogue entries from raw, uncurated infrastructure and repository sources (e.g., git commit logs, repo files, Kubernetes/container deployment descriptors, CI configs, infra registries) rather than reading a static, pre-existing synthetic catalogue.

### 1.2 Is O3 detecting services that NO LONGER EXIST (liveness, registry, traffic signals)?
* **Verdict:** **NO. O3 IS CURRENTLY MISLABELLED.**
* **Evidence:** In `src/o3_design/detector.py`:
  * O3 is currently implemented as an arbitrary `GradientBoostingClassifier` trained on synthetic tabular fields (`days_since_commit`, `owner_tenure_days`, `commit_velocity_30d`, `num_open_issues`).
  * It attempts to predict a static `ground_truth_label` indicating whether a service is "problematic/stale".
  * **CLOUD-96 Requirement:** O3 must specifically identify **ghost / zombie / non-existent services**—services that exist in catalogue/code/configs but have ceased to exist in production (or vice-versa), detected via discrepancy analysis across:
    1. Active runtime/traffic telemetry (e.g., ingress/mesh logs, zero traffic over time window),
    2. Infrastructure liveness/heartbeat probes,
    3. Service registry / cluster discovery state.

### 1.3 KPI Definitions: Spec Alignment
* **Verdict:** **ALL 6 CURRENT KPIS DIFFER FROM SPEC.**
* Current implementation vs. CLOUD-96 required definitions:

| KPI | CLOUD-96 Required Definition | Current Repo Implementation | Discrepancy & Status |
|---|---|---|---|
| **KPI-1** | **Evaluation Rubric for Derivation Quality / Completeness** (graded score across required fields derived from raw sources) | Departed owner precision $\ge 0.80$ | **MISMATCH**: Replaced rubric evaluation with static boolean precision. |
| **KPI-2** | **Detection Accuracy Over Time** (measured across dynamic temporal snapshots / lifecycle drift) | Static stale service recall $\ge 0.80$ | **MISMATCH**: Evaluated on single frozen time snapshot `2026-11-22T00:00:00Z` without dynamic time series. |
| **KPI-3** | **Rubric Evaluation for Non-Existent Service Detection** (scoring precision/recall against liveness/traffic ground truth) | F1 model lift $\ge 5\text{ pp}$ | **MISMATCH**: Arbitrary delta test between rule and tree classifier instead of rubric. |
| **KPI-4** | **Recovery %** (percentage of degraded/corrupted catalogue entities successfully restored/reconciled upon recovery) | End-to-end execution latency ($t < 2.0\text{ s}$) | **MISMATCH**: Measured Wall-clock latency instead of state recovery percentage. |
| **KPI-5** | **Error Rate $\le 0.80 \times \text{O2}$** (O3 error rate must be at most 80% of O2 error rate) | Degraded mode flags known-bad services | **MISMATCH**: Replaced error rate ratio with a boolean presence check. |
| **KPI-6** | **Latency $p_{95} \le 0.80 \times \text{O2}$** ($p_{95}$ latency of O3 $\le 80\%$ of baseline or strict relative budget) | Negative test: 0 false alarms on 2 active services | **MISMATCH**: Replaced $p_{95}$ relative latency benchmark with negative test assertions. |

### 1.4 Data Leakage & Partitioning Audit
* **Verdict:** **SEVERE DATA LEAKAGE DETECTED; ZERO PARTITION INTEGRITY.**
* **Honest Findings:**
  1. **Direct Label Derivability:** In `src/o3_design/detector.py` line 90:
     * The feature vector includes `owner_hr_active` and `days_since_commit`.
     * In the synthetic fixtures, `ground_truth_label = true` was assigned explicitly when `owner` was departed or `commit > 90d` or `status == "retired"`.
     * The model is directly learning the synthetic rule generator's deterministic formula rather than generalising from observable signals.
  2. **Train/Test Leakage:**
     * The entire dataset has only **10 synthetic rows**.
     * Line 116 in `src/o3_design/detector.py`: `clf.fit(X, y)` fits on **100% of all data**, and then `clf.predict_proba(X)` predicts on the **exact same training data** to emit flags!
     * The 5-fold CV prints a warning: `The least populated class in y has only 4 members, which is less than n_splits=5`.
  3. **Absence of Partitions:** There is no frozen evaluation partition. The test files, training code, and demo all hit the same `fixtures/service_catalogue.json`.

### 1.5 Missing System Components
* **Frontend:** `frontend/` directory is **COMPLETELY MISSING**. (No UI, dashboard, or service portal visualizer).
* **Testbed Simulator:** **MISSING**. There is no time-series simulator driving dynamic changes (commits, deploys, traffic drops, HR departures, container terminations) over time.
* **Frozen Acceptance Partition:** **MISSING**.

---

## 2. Requirement-by-Requirement Audit Matrix

### Objectives (O1–O5)
| ID | Requirement | Status | File Evidence | Notes |
|---|---|---|---|---|
| **O1** | Problem formulation & taxonomy of service staleness/ownership | **PARTIAL** | `docs/final-report.md` | Problem described, but taxonomy is simplistic (stale/retired only). |
| **O2** | Automated catalogue-entry derivation from infra/repo sources | **MISSING** | `src/o2_baseline/detector.py` | Mislabelled. Does not derive catalogue; only queries pre-existing static catalogue. |
| **O3** | Detection of services that no longer exist (traffic, liveness, registry) | **MISSING** | `src/o3_design/detector.py` | Mislabelled. Does not consume traffic, heartbeats, or registries. |
| **O4** | Integrated system with degraded mode & recovery | **PARTIAL** | `src/integration/app.py` | Degraded flag toggle exists, but degraded mode does not reconcile derived catalogue state. |
| **O5** | Rigorous evaluation against baseline & ablation | **MISSING** | `reports/acceptance-evidence.json` | Compromised by data leakage and wrong KPI definitions. |

---

### Functional Requirements (FR-1..7)
| ID | Description | Status | File Evidence | Notes |
|---|---|---|---|---|
| **FR-1** | Ingestion of raw repository/git metadata | **MISSING** | `fixtures/` | Uses synthetic JSON; does not parse git repos or manifests. |
| **FR-2** | Ingestion of infrastructure/container/mesh signals | **MISSING** | None | No ingress/traffic/heartbeat ingestion layer. |
| **FR-3** | Catalogue entry derivation engine | **MISSING** | `src/o2_baseline/` | Static catalogue read instead of derivation. |
| **FR-4** | Non-existent / ghost service detector | **MISSING** | `src/o3_design/` | Standard tabular classifier instead of discrepancy engine. |
| **FR-5** | Ownership and departed-owner attribution | **PARTIAL** | `src/o2_baseline/detector.py` | Matches email against static list; no commit/PR authorship derivation. |
| **FR-6** | Degraded mode upon component/source failure | **PARTIAL** | `src/integration/app.py` | Mocked endpoint toggle; no real network/source failure handling. |
| **FR-7** | Interactive visualization / Operator Frontend | **MISSING** | `frontend/` | Directory does not exist. |

---

### Non-Functional Requirements (NFR-1..6)
| ID | Description | Status | File Evidence | Notes |
|---|---|---|---|---|
| **NFR-1** | Reproducibility (pinned seeds, lockfiles, digests) | **DONE** | `Makefile`, `requirements.lock`, `docker/Dockerfile` | Pinned seeds, `--require-hashes`, base digest specified. |
| **NFR-2** | Latency performance ($p_{95}$ budget) | **PARTIAL** | `tests/test_integration.py` | Wall-clock latency measured, but not at $p_{95}$ across dynamic load. |
| **NFR-3** | Resilience & zero crash on corrupted inputs | **PARTIAL** | `tests/acceptance/test_kpi_acceptance.py` | Basic degraded-mode test; needs schema corruption tests. |
| **NFR-4** | Data integrity & strict no-leakage partition | **MISSING** | `fixtures/service_catalogue.json` | 100% overlap between train and test data. |
| **NFR-5** | Open API documentation export | **DONE** | `docs/openapi.json` | OpenAPI 3.1.0 specification generated. |
| **NFR-6** | Portability across standard OS / container environments | **DONE** | `docker/Dockerfile` | Linux container spec with Python 3.11.9. |

---

### Key Performance Indicators (KPI-1..6)
| ID | Spec Description | Status | File Evidence | Notes |
|---|---|---|---|---|
| **KPI-1** | Catalogue derivation rubric score | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as owner precision. |
| **KPI-2** | Detection accuracy over dynamic time | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as static recall. |
| **KPI-3** | Ghost service detection rubric score | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as F1 lift test. |
| **KPI-4** | Recovery % of catalogue state | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as latency test. |
| **KPI-5** | Error rate $\le 0.80 \times \text{O2}$ | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as boolean flag check. |
| **KPI-6** | Latency $p_{95} \le 0.80 \times \text{O2}$ | **MISSING** | `tests/acceptance/test_kpi_acceptance.py` | Misimplemented as negative false-positive test. |

---

### Acceptance Criteria (AC-1..4) & Negative Tests (NT-1..5)
| ID | Requirement | Status | File Evidence | Notes |
|---|---|---|---|---|
| **AC-1** | Automated clean rebuild verification | **DONE** | `Makefile` (`clean-rebuild`) | Clean rebuild targets and reports generation working. |
| **AC-2** | Full derivation from raw fixtures | **MISSING** | `fixtures/` | No raw git/infra logs present to derive from. |
| **AC-3** | Dynamic drift simulation & detection | **MISSING** | None | No temporal simulator. |
| **AC-4** | Seamless degraded fallback & state recovery | **PARTIAL** | `src/integration/app.py` | API toggles mode, but doesn't reconcile corrupted state. |
| **NT-1** | Active service with zero commit drift (no false alarm) | **DONE** | `tests/acceptance/test_kpi_acceptance.py` | `svc-payments` tested. |
| **NT-2** | Maintained service with periodic low commit velocity | **DONE** | `tests/acceptance/test_kpi_acceptance.py` | `svc-analytics-worker` tested. |
| **NT-3** | Ingestion of malformed/unparseable raw configs | **MISSING** | None | No parser fuzzing tests. |
| **NT-4** | Partial telemetry blackout (missing metrics) | **MISSING** | None | Not tested. |
| **NT-5** | Corrupted HR feed with duplicate/null emails | **MISSING** | None | Not tested. |

---

### Deliverables (D1–D7)
| Deliverable | Required Content | Status | File Evidence | Gap / Rework Required |
|---|---|---|---|---|
| **D1** | Pinned `clean-rebuild` in clean container | **DONE** | `Makefile`, `docker/Dockerfile` | Needs updating once O2/O3/KPIs are fixed. |
| **D2** | Evidence manifest CSV | **PARTIAL** | `docs/evidence-manifest.csv` | Points to synthetic catalogue; must point to raw fixtures and simulator. |
| **D3** | Operating guide, OpenAPI, runbook, install guide | **PARTIAL** | `docs/operating-guide.md`, `docs/openapi.json` | Covers current API; needs updating with real O2/O3 architecture. |
| **D4** | Traceability matrix | **PARTIAL** | `docs/traceability.csv` | Currently traces to wrong KPI definitions. |
| **D5** | Final report | **PARTIAL** | `docs/final-report.md` | Contains numbers from the flawed evaluation; needs real numbers. |
| **D6** | Walkthrough demo script | **PARTIAL** | `docs/demo-script.md` | Steps do not demonstrate raw derivation or traffic-based ghost detection. |
| **D7** | Contributions, poster, video storyboard | **PARTIAL** | `docs/contributions.md`, `docs/poster-outline.md`, `docs/video-storyboard.md` | Must be updated once true O2/O3/KPIs are in place. |

---

## 3. Prioritized Proposed Fix Plan

To bring the repository into 100% compliance with CLOUD-96, the following phased plan is proposed:

### Phase A: Architecture & Fixture Alignment (High Priority)
1. **Raw Source & Simulation Fixtures (`fixtures/raw/`):**
   * Create uncurated raw source fixtures: Git log dumps, Kubernetes manifest files (`deployment.yaml`), Ingress routes, and raw HR export CSVs.
   * Add a dynamic **Testbed Simulator (`src/simulator/`)** that generates time-series telemetry: service liveness heartbeats, HTTP traffic logs (requests/sec), and employee departure events over a 180-day simulated timeline.
2. **True O2 Catalogue Derivation Engine (`src/o2_baseline/derivation.py`):**
   * Implement genuine catalogue derivation from git commit authors + Dockerfiles + K8s manifests.
   * Implement baseline rule-based ghost service detection (flagged if registered in manifests but zero heartbeat in registry).
3. **True O3 Ghost/Non-Existent Service Detection Engine (`src/o3_design/ghost_detector.py`):**
   * Implement discrepancy detection comparing derived catalogue vs active traffic/liveness telemetry.
   * Model likelihood of ghost/non-existent state without leaking ground truth labels.
4. **Data Partitioning & Leakage Elimination:**
   * Split the testbed into a **Training/Calibration Set** (first 90 days / services 1–20) and a **Strictly Frozen Acceptance Partition** (days 91–180 / services 21–40).

### Phase B: KPI & Acceptance Test Alignment (High Priority)
5. **Exact CLOUD-96 KPI Implementation:**
   * **KPI-1:** Derivation Rubric Score (completeness and field accuracy of derived catalogue entries against ground truth).
   * **KPI-2:** Accuracy Over Time (time-series evaluation tracking precision/recall across the 180-day timeline).
   * **KPI-3:** Ghost Service Rubric Score (evaluating ghost detection against injected service teardowns).
   * **KPI-4:** Recovery % (percentage of catalogue and ghost states reconciled after fault recovery).
   * **KPI-5:** Error Rate Ratio ($\text{Error}_{\text{O3}} \le 0.80 \times \text{Error}_{\text{O2}}$).
   * **KPI-6:** Relative Latency ($p_{95\text{ O3}} \le 0.80 \times p_{95\text{ O2}}$ or strict latency budget).
6. **Negative & Adversarial Tests (NT-1..5):**
   * Implement corrupted manifests, truncated git histories, traffic dropouts, and malformed HR records.

### Phase C: Operator Frontend & Integration (Medium Priority)
7. **Frontend Implementation (`frontend/`):**
   * Lightweight web UI / dashboard (e.g., interactive dashboard / HTML5 + JS client or Streamlit/FastAPI static mount) displaying:
     * Derived Catalogue,
     * Ghost/Non-existent Service Alerts with traffic graphs,
     * Degraded-Mode Status & One-Click Recovery.

### Phase D: Documentation & Deliverables Update (Final Priority)
8. **Update Deliverables D1–D7:**
   * Re-run `make clean-rebuild` across the real partition and populate `reports/acceptance-evidence.json`.
   * Update `docs/evidence-manifest.csv`, `docs/traceability.csv`, `docs/final-report.md`, `docs/operating-guide.md`, `docs/demo-script.md`, `docs/poster-outline.md`, and `docs/video-storyboard.md` with true numbers and diagrams.

---

**Auditor Recommendation:** Do not proceed with feature expansion until this Fix Plan is formally approved.
