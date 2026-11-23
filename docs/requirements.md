# CLOUD-96: Formal Requirements Specification
**Project:** Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Reference:** Backstage (github.com/backstage/backstage)  
**Date:** 2026-11-22  
**Status:** **FROZEN v1.0**

---

## 1. Objectives (O1–O5)
* **O1 (Problem Validation & Architecture):** Validate problem of catalogue decay; freeze requirements, system boundary, 3 ADRs, risk register, and evaluation rubrics before O2/O3 code is written.
* **O2 (Reference Derivation):** Reference derivation pipeline constructing software catalogue entries from raw infrastructure (Kubernetes manifests, docker-compose) and repository sources (CODEOWNERS, catalog-info.yaml, git commit logs).
* **O3 (Stale & Ghost Service Detection):** Contribution subsystem detecting catalogue entries describing services that no longer exist or are inactive using multi-signal corroboration (heartbeat, ingress traffic, registry, deploy recency, dependencies).
* **O4 (Ownership & System Integration):** Detect ownership decay (departed owners, transferred team members, empty groups); provide successor suggestions; integrate backend, frontend, mock directory, degraded mode, telemetry, and automated recovery.
* **O5 (Independent Acceptance):** Independently validate catalogue accuracy against ground truth over a 180-day timeline across representative, boundary, and failure conditions on a frozen acceptance partition.

---

## 2. Functional Requirements (FR-1..7)
* **FR-1 (Ingestion & Quality Gates):** Ingest raw manifests, catalog-info.yaml, git history, and runtime telemetry. Validate schema, provenance, and units; quarantine bad/unparseable inputs into a quarantine log without crashing.
* **FR-2 (Reproducible O2 Baseline):** Implement O2 reference derivation reproducing catalogue state via `make reference` using an independent expected-result oracle.
* **FR-3 (Independent O3 Subsystem):** Independently testable O3 stale-service detector with versioned configuration, pluggable signals, calibrated confidence, and ablation reporting.
* **FR-4 (O4 Ownership Verification):** Query directory service with circuit breaker and TTL cache; flag owners as `VALID`, `DEPARTED`, `TRANSFERRED`, `GROUP_EMPTY`, or `UNKNOWN`. Generate ranked successor suggestions (team lead, last committer, CODEOWNERS).
* **FR-5 (Core Catalogue API & Schema):** Serve `/entities`, `/entities/{id}`, `/entities/{id}/evidence`, `/people`, `/teams`, `/ingest`, `/health`, `/ready`, `/metrics`, and `/config`. Every entity must state `staleness_state` (`ACTIVE`, `STALE`, `UNKNOWN`, `ORPHANED`), `confidence`, and `last_verified`.
* **FR-6 (Complete Operable System):** Deliver backend (FastAPI), separate frontend (React + Vite + TypeScript), and standalone testbed (generator, mock directory, workload, fault injector).
* **FR-7 (Degraded Mode & Resilient Recovery):** Detect failures (e.g. NT-1, directory down); switch to safe/degraded response (labeling `UNKNOWN` or serving last-known with age banner); reconcile desired vs observed state on recovery without lost work.

---

## 3. Non-Functional Requirements (NFR-1..6)
* **NFR-1 (KPI Compliance):** Meet all target values across KPI-1 through KPI-6 under the declared resource envelope.
* **NFR-2 (Negative Test Resilience):** Pass all negative tests (NT-1 through NT-5 plus corrupted inputs); no critical defect hidden by an average.
* **NFR-3 (Service Level Objectives):** Define and uphold formal SLOs in `docs/slo.md` (Availability $\ge 99.5\%$, Latency $p_{95} \le 50\text{ ms}$, Recovery Time $\le 15\text{ s}$).
* **NFR-4 (Idempotency & Concurrency):** Ingest and reconciliation must be idempotent, keyed by `(source, snapshot_id, content_hash)` with durable checkpoints; replays must not duplicate entities or corrupt lineage.
* **NFR-5 (DevOps & Reproducibility):** Zero unpinned packages; hash-pinned lockfiles; deterministic seeds; Docker base image pinned by SHA256 digest; one-command `make clean-rebuild`.
* **NFR-6 (Observability & Auditability):** Structured JSON logs with correlation IDs, Prometheus `/metrics`, audit event logging for all ownership and staleness transitions.

---

## 4. Key Performance Indicators (KPI-1..6)
* **KPI-1 (Stale Entries Detected Rubric):** Dimensionless 0–100 rubric score evaluated by two independent human raters. Target: $\ge 80.0$ and $\ge 5$ points above O2. Automated scorers produce pre-score only.
* **KPI-2 (Catalogue Accuracy Over Time %):** Target: $\ge \text{O2} + 3.0\text{ percentage points}$ over 180-day timeline across weekly snapshots against ground truth.
* **KPI-3 (Manual Upkeep Required Rubric):** Dimensionless 0–100 rubric score measuring operator burden reduction. Target: $\ge 80.0$ and $\ge 5$ points above O2.
* **KPI-4 (Recovery Rate Under Fault Injection %):** Percentage of catalogue entities successfully reconciled following fault injection and recovery. Target: $\ge \text{O2} + 3.0\text{ pp}$ (or $\ge 90.0\%$).
* **KPI-5 (Service Error Rate at Declared Load %):** Measured with a real load test (50 req/s for 60 s). Target: $\text{Error}_{\text{final}} \le 0.80 \times \text{Error}_{\text{O2}}$.
* **KPI-6 (Request Latency $p_{95}$ ms):** Measured across $\ge 30$ trials with monotonic clock and warm-up. Target: $p_{95\text{ final}} \le 0.80 \times p_{95\text{ O2}}$ at equal or better quality.

---

## 5. Acceptance Conditions (AC-1..4) & Negative Tests (NT-1..5)
* **AC-1:** Weekly snapshots evaluated over 180-day timeline against independent ground truth oracle.
* **AC-2:** Boundary conditions verified (unregistered retired services, departed owners, ghost services).
* **AC-3:** Representative workload combined with an independent fault campaign.
* **AC-4:** Frozen resource envelope (identical CPU/RAM limits for baseline and final comparisons).
* **NT-1:** Catalogue lists departed owners $\to$ detected and flagged `DEPARTED`.
* **NT-2:** Retired services never deregistered $\to$ detected via telemetry and flagged `STALE`.
* **NT-3:** People consult catalogue and lose time twice $\to$ stale entries carry explicit confidence and staleness warnings.
* **NT-4:** Partial failure leaves desired and observed state inconsistent $\to$ durable reconciliation reconciles state.
* **NT-5:** Retry/timeout/concurrency duplicates work $\to$ idempotent deduplication ensures zero duplicates.
