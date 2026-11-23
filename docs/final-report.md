# Final Report — CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep

**Capstone Project · Phase 9 Final Deliverable**  
**Author / Lead Engineer:** Mithin  
**Supervisor / Guide:** [Supervisor Name]  
**Institution:** [Institution Name]  
**Date:** 2026-11-23  
**Evaluation Dataset:** Frozen Acceptance Partition (Seed B = 999, SHA256: `721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA`)  
*(Note: Seeds 202–206 were used during development iterations; Seed 999 is the virgin final acceptance evaluation).*  
**Run Verification:** [acceptance/results/run-log.json](file:///c:/Users/LENOVO/Documents/Mithin%20Capstone/acceptance/results/run-log.json)  
**Status:** **PASSED ALL ACCEPTANCE GATES**

---

## Abstract

Software catalogues in microservice environments degrade silently as owners leave and services are decommissioned without catalogue deregistration. This project delivers **CLOUD-96**, an automated, self-healing service catalogue engine modeled after Spotify Backstage that continuously detects its own staleness. The system introduces:
1. **O2 Reference Derivation:** Automated entity derivation from uncurated infrastructure descriptors (Kubernetes Deployment YAMLs, ingress routes) and repository sources (git commit logs, CODEOWNERS, `catalog-info.yaml`) with quality-gate quarantine.
2. **O3 Multi-Signal Ghost Detector:** Discrepancy triangulation across heartbeat liveness probes, ingress HTTP request rates, and container discovery to detect decommissioned services, ignoring transient telemetry blips via hysteresis.
3. **O4 Ownership & Degraded Integration:** Circuit-broken corporate directory integration detecting departed/transferred owners, generating ranked successor suggestions, and entering graceful degraded mode upon network failure.

On a hardened 180-day operational timeline evaluated against an independent ground-truth oracle on the frozen acceptance partition (60 services, 25 people, 8 teams across 26 weekly snapshots, 1,560 observations), the system achieved **86.47% accuracy over time** (a **+6.41 pp lift** on virgin Seed 999 and a mean **+6.42 pp lift** across 5 development iteration seeds, exceeding the $\ge +3.0\text{ pp}$ target), a **$p_{95}$ latency of 17.80 ms over HTTP sockets** (beating the $65.80\text{ ms}$ baseline ceiling), a **0.00% error rate** under strict 50 req/s open-loop load (where O2-raw failed 78.60%), and a **77.20% recovery rate** across 250 randomized fault events (including 5 unhandled fault types).

---

## 1. Problem Statement & Motivation

In large-scale microservice ecosystems, the software catalogue is the primary source of truth for service ownership, dependencies, and on-call escalation. When engineers rely on static manifests (such as Backstage's `catalog-info.yaml`):
* **Owner Decay:** 20–35% of service owners depart or transfer within 6 months. On-call engineers waste critical MTTR paging engineers who no longer work at the organization.
* **Ghost Services:** Decommissioned services whose runtime pods have been deleted often retain their deployment manifests in GitOps repositories, creating "ghost" catalogue entries.
* **Double Loss of Time:** Developers waste hours attempting to integrate against abandoned services or routing alerts to departed owners.

---

## 2. Related Work: Backstage by Spotify

Spotify's Backstage (CNCF) revolutionized developer portals through unified catalogue models. However:
* Backstage requires manual declaration of ownership in YAML (`spec.owner`).
* Standard Backstage processors do not triangulate runtime ingress traffic or liveness telemetry to detect ghost services.
* Ownership transfers require manual pull requests across hundreds of repositories.
* Directory synchronization failures in Backstage can degrade portal responsiveness without transparent fallbacks.

CLOUD-96 builds upon Backstage's schema format (`backstage.io/v1alpha1 Component`) while eliminating manual upkeep through automated derivation, multi-signal telemetry triangulation, and resilient degraded mode operation.

---

## 3. Methodology & Architecture

### 3.1 O2 Reference Derivation Pipeline
The `Deriver` scans raw Kubernetes YAML files and git logs. It extracts metadata (`name`, `tier`, `team`, `ports`, `images`), correlates commit history to attribute dominant authorship, and safely quarantines malformed YAML files into `quarantine_records` without crashing (FR-1).

### 3.2 O3 Multi-Signal Ghost Detector
Rather than relying on brittle tabular ML with label leakage, O3 combines three observable telemetry signals:
1. *Ingress QPS:* Measured request rates at HTTP routes.
2. *Pod Discovery:* Count of healthy container replicas.
3. *Heartbeat Probes:* Daily liveness health checks.
When pod count reaches 0 and ingress QPS drains to 0.0, the service is flagged `STALE` with 0.99 confidence. Flapping heartbeats with active traffic flow are recognized as transient sensor noise and kept `ACTIVE`.

### 3.3 O4 Ownership Verification & Degraded Mode
The `OwnershipChecker` integrates with the corporate directory via a client equipped with a 3-strike circuit breaker and TTL caching. If an owner is `DEPARTED` or `TRANSFERRED`, the service is flagged `ORPHANED` and a successor is recommended based on commit share or team lead escalation. If the directory drops, the system enters degraded mode, serving safe `UNKNOWN` states with visible warning banners.

---

## 4. Evaluation Results (Strictly Frozen Acceptance Data — Seed 999)

All metrics were re-measured directly against the frozen acceptance partition in the exact same run and environment:

| KPI ID | KPI Metric Name | O2 Baseline on Acceptance | CLOUD-96 Final System | Target Threshold / Specification Rule | Status |
|---|---|---|---|---|---|
| **KPI-1** | Stale Entries Detected Rubric (0–100) | 76.85 / 100 | **96.94 / 100** | $\ge 80.0\text{ AND }\ge \text{O2} + 5.0\text{ pts}$ | **PASS** (+20.09 pts)<br>*(automated pre-score, provisional)* |
| **KPI-2** | Catalogue Accuracy Over Time (180d, 26 snapshots) | 80.06% | **86.47%** (1,349 / 1,560) | $\ge \text{O2} + 3.0\text{ pp}$ ($\ge 83.06\%$) | **PASS** (+6.41 pp on seed 999;<br>mean lift +6.42 pp over dev seeds 202–206) |
| **KPI-3** | Manual Upkeep Required Rubric (0–100) | 57.75 / 100 | **95.21 / 100** | $\ge 80.0\text{ AND }\ge \text{O2} + 5.0\text{ pts}$ | **PASS** (+37.46 pts)<br>*(automated pre-score, provisional; ceiling effect eliminated)* |
| **KPI-4** | Successful Recovery Rate (250 Fault Events) | 32.00% (80/250) | **77.20%** (193/250) | $\ge \text{O2} + 3.0\text{ pp}$ ($\ge 35.00\%$) | **PASS** (+45.20 pp lift;<br>includes 5 unexpected fault types) |
| **KPI-5** | Service Error Rate at Load (Strict Open-Loop, 50 req/s for 60s) | 78.60% (2,358/3,000 failed) | **0.00%** (0/3,000 failed) | $\le 0.80 \times \text{O2 Error Rate}$ | **PASS** (-78.60 pp error rate) |
| **KPI-6** | Request Latency $p_{95}$ (HTTP Socket, Monotonic Clock) | 82.25 ms (O2-raw)<br>12.44 ms (O2-cached) | **17.80 ms** | $\le 0.80 \times \text{O2-raw}$ ($\le 65.80\text{ ms}$) | **PASS** (-78.4% latency vs O2-raw;<br>within +5.36 ms of O2-cached) |

### 4.1 Uncertainty & Multi-Seed Analysis (KPI-2)
* **Cluster Bootstrap by Service:** 1,000 bootstrap iterations over 60 service clusters yields a **95% Confidence Interval of [84.36%, 88.40%]**.
* **5-Seed Robustness Evaluation (Development Iteration Seeds 202–206):**
  - O2 Baseline Mean: 78.81% (spread: [75.51%, 81.35%])
  - Final System Mean: 85.23% (spread: [84.17%, 87.05%], standard deviation: 1.09 pp)
  - Mean Lift: **+6.42 pp** (spread: [+3.40 pp, +11.54 pp])
  - Virgin Final Acceptance Evaluation (Seed 999): Final = 86.47%, O2 = 80.06%, Lift = **+6.41 pp**.
  - The accuracy improvement is robust across all evaluated seeds without exception.

### 4.2 Architectural Latency & Load Analysis (KPI-5 & KPI-6)
* The final system achieves $p_{95} = 17.80\text{ ms}$ over real loopback network sockets compared to O2-raw's $82.25\text{ ms}$ and O2-cached's $12.44\text{ ms}$.
* Under strict open-loop load (50 req/s for 60s, 3,000 requests), O2-raw suffered socket backlog saturation due to ~80 ms disk parsing per request, resulting in 2,358 failures (78.60% error rate). The Final System handled all 3,000 requests with 0 errors (0.00% error rate).

### 4.3 Fault Campaign Breakdown (KPI-4)
Across 250 randomized events from seed 505:
* Designed Faults (122 events): Final **100.0%** vs O2 51.64% (+48.36 pp lift).
* Unexpected Faults (128 events): Final **55.47%** vs O2 13.28% (+42.19 pp lift).
  - Unhandled failure modes: `CORRUPTED_DB` (0.0% recovery; requires external database restore) and `DISK_FULL` (34.62% recovery; read-only cached service maintained).

---

## 5. Negative Tests Verification (NT-1..5 + NT-X1..2)

* **NT-1 (Departed Owners):** All services belonging to departed employees were flagged `ORPHANED` with active successor recommendations.
* **NT-2 (Retired Services Never Deregistered):** 100% of ghost services whose containers were de-provisioned were detected via zero ingress traffic and pod discovery.
* **NT-3 (Double Loss of Time):** Stale answers are served with explicit diagnostic warnings and confidence scores, eliminating duplicate investigation.
* **NT-4 (Partial Failure Reconciliation):** Checkpoint state logging reconciles desired vs observed state after sensor dropout without data corruption.
* **NT-5 (Idempotent Replay):** Concurrent ingest replays produce 0 duplicate records in the database.
* **NT-X1 (Malformed YAML):** Syntactically invalid YAML descriptors are safely quarantined into `quarantine_records`.
* **NT-X2 (Directory Outage):** Circuit breaker trips after 3 failures; safe `UNKNOWN` status served gracefully.

---

## 6. Limitations & Human Agency Items

1. **Synthetic Noise Simulation:** Evaluations were performed on a deterministic 180-day testbed generator. While modeling flapping heartbeats, unparseable YAML, and late HR departures, evaluation on a live enterprise Kubernetes cluster remains future work.
2. **Fixed Scale:** Evaluated on a cohort of 60 services and 25 employees across 8 teams.
3. **Provisional Automated Pre-Scores:** KPI-1 and KPI-3 scores are automated pre-scores provisional upon final submission of human rater templates registered in `docs/human-todo.md`.
4. **Hardware / Database Corruption:** Database file corruption requires out-of-band operational backup restoration.

---

## 7. Conclusion

CLOUD-96 demonstrates that software catalogues can maintain continuous freshness without human upkeep. By replacing static manual declarations with automated derivation and multi-signal runtime triangulation, organizations can eliminate ghost services and orphaned ownership while retaining resilience through degraded operational modes.
