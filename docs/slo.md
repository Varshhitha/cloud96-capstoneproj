# Service Level Objectives (SLOs) & Reliability Contracts

**System:** CLOUD-96 Self-Healing Service Catalogue  
**Version:** 1.0.0  
**Effective Date:** 2026-11-22  

---

## 1. Declared Production Load
The following load profile defines the standard operating conditions for all SLO measurements:
* **Nominal Request Rate:** 50 requests/second.
* **Peak Surge Rate:** 150 requests/second.
* **Duration:** Continuous 60-second measurement window.
* **Portfolio Scale:** Up to 500 microservice entities, 100 teams.

---

## 2. Core Service Level Indicators (SLIs) and Objectives (SLOs)

| Objective ID | Metric / SLI | Target Objective (SLO) | Measurement Method | Degraded Threshold |
|---|---|---|---|---|
| **SLO-01** | **Catalogue Availability** | **$\ge 99.5\%$** successful responses (`200 OK`) | HTTP probe on `/entities` over rolling 15m | $< 98.0\%$ trips pager |
| **SLO-02** | **Tail Request Latency ($p_{95}$)** | **$\le 50.0\text{ ms}$** under declared 50 req/s load | Server-side request duration timer | $> 100.0\text{ ms}$ warning |
| **SLO-03** | **Degraded Recovery Time** | **$\le 15.0\text{ seconds}$** to full operational state upon component recovery | Time from fault reset to `/health` mode="full-operational" | $> 30.0\text{ seconds}$ |
| **SLO-04** | **Data Integrity & Idempotency** | **$100\%$** idempotent (0 duplicated records on retry/replay) | SHA-256 hash check across consecutive ingest replays | $< 100\%$ critical failure |
| **SLO-05** | **Ghost Detection Accuracy** | **$\ge 90.0\%$** accuracy across 180-day operational lifecycle | Weekly snapshot comparison against independent ground truth | $< 85.0\%$ |

---

## 3. Degraded Mode Operational Contracts

When an external dependency fails, CLOUD-96 engages automated degraded modes:

### 3.1 Directory Service Failure (LDAP / HR Outage)
* **Trigger:** Circuit breaker opens after 3 consecutive directory query timeouts ($\ge 2.0\text{ s}$).
* **Degraded Behavior:**
  * System remains 100% available for reads.
  * Owner status is labeled `UNKNOWN` with an explicit warning banner: *"Corporate directory unreachable; serving cached or unverified state."*
  * `/health` reports `status: "degraded"`, `mode: "degraded-directory-down"`.
* **Recovery:** Half-open probe every 30 seconds automatically resets circuit upon first healthy response.

### 3.2 Telemetry Sensor Blackout (Ingress / Heartbeat Probe Failure)
* **Trigger:** Probe collector reports zero incoming telemetry samples for $> 60\text{ seconds}$.
* **Degraded Behavior:**
  * System enters safe fail-closed mode: **NEVER** marks a service `STALE` or `ACTIVE` without fresh signals; sets state to `UNKNOWN`.
  * `/health` reports `status: "degraded"`, `mode: "degraded-probes-down"`.
* **Recovery:** Ingestion of fresh telemetry frame immediately resumes multi-signal triangulation.
