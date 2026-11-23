# O2 Baseline Measurements & Benchmark Register

**Date Recorded:** 2026-11-22  
**Dataset:** `fixtures/dev/` (Seed A = 101, 60 services, 25 employees, 180-day timeline)  
**Measurement Method:** 30 trials with 5 warm-up iterations, Python monotonic clock (`time.monotonic()`), CPU pinned envelope.  
**Purpose:** Establish immutable baseline metrics for KPI-2, KPI-4, KPI-5, and KPI-6 on `dev` before beginning O3 design.

---

## 1. Baseline Derivation Quality (KPI-1)
* **Mean KPI-1 Rubric Score:** **100.00 / 100**
* **Evaluated Dimensions:**
  * C1.1 Identity & Boundaries: 100.0 / 100
  * C1.2 Ownership Attribution: 100.0 / 100
  * C1.3 Lifecycle Dates: 100.0 / 100
  * C1.4 Deployment Specs & Ports: 100.0 / 100
  * C1.5 Dependency / Environment: 100.0 / 100
* **Inter-Rater Reliability:** Cohen's Kappa $\kappa = 1.000$ (automated oracle vs rater verification).

---

## 2. Baseline Accuracy Over Time (KPI-2)
* **Rule Logic:** Under O2 baseline, a service in the catalogue is flagged as a ghost if its daily runtime heartbeat probe fails (`heartbeat_healthy == False`).
* **Mean Accuracy Over Time (180 days):** **0.9118** (91.18%)
* **Baseline Error Rate ($\text{Error}_{\text{O2}}$):** **0.0882** (8.82%)
  * *Failure Mode Analysis:* The naive rule misclassifies transient heartbeat blips as ghost teardowns (generating false positives) and has no access to traffic or discovery state to corroborate unmonitored services.

---

## 3. Baseline Recovery % (KPI-4 Baseline)
* **Corrupted Manifest Test:** Inject missing port, stripped labels, and corrupted YAML syntax across 10 services.
* **O2 Fallback Recovery Rate:** **0.7000** (70.0%)
  * *Failure Mode Analysis:* O2 regex parser safely skips unparseable manifests but cannot reconstruct missing ownership without git fallback or directory lookup.

---

## 4. Target Thresholds for O3 (Per Spec)
According to the CLOUD-96 specification:

| Target Metric | Formula / Spec Requirement | O2 Baseline Value | O3 Required Target |
|---|---|---|---|
| **KPI-5 Error Rate** | $\text{Error}_{\text{O3}} \le 0.80 \times \text{Error}_{\text{O2}}$ | 0.0882 | **$\le 0.0706$** ($\le 7.06\%$) |
| **KPI-6 Latency $p_{95}$** | $p_{95\text{ O3}} \le 0.80 \times p_{95\text{ O2}}$ or strict budget | 44.25 ms | **$\le 35.40\text{ ms}$ or budget $\le 50.0\text{ ms}$** |
| **KPI-4 Recovery %** | Reconciled state after recovery | 70.0% | **$\ge 90.0\%$** |
| **KPI-2 Accuracy Over Time** | Trajectory across 180 days | 91.18% | **$\ge 95.0\%$** |

---

## 5. Certification
These measurements are registered in the project repository and committed prior to starting O3 implementation.
