# 5-Minute Demo Video Storyboard — CLOUD-96

**System:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Total Runtime:** 5 min 00 s  
**Format:** Screen recording + voiceover + presentation slides  
**Author / Lead Engineer:** Mithin  

---

## Shot List

### [00:00–00:45] Title Card & Problem Hook
* **Visual:** Slide with project title, author, institution, and problem statement graphic illustrating a departed engineer and an orphaned service.
* **Voiceover:**
  > "What happens when the lead engineer who owns your core payments service quietly leaves the company? In a monolithic team, that might be noticed quickly. In a microservice ecosystem with dozens of teams and hundreds of services, it becomes invisible technical debt. 20 to 35 percent of service owners move on within six months, and decommissioned services linger in GitOps manifests long after their containers are killed. Welcome to CLOUD-96: a self-healing software catalogue that detects its own staleness without manual upkeep."

---

### [00:45–01:30] Architectural Overview
* **Visual:** Architectural flowchart showing Kubernetes YAMLs and git logs flowing into O2 Derivation, telemetry probes flowing into O3 Multi-Signal Triangulation, HR directory updates feeding O4 Ownership Reconciliation, and the React + Vite frontend communicating over FastAPI REST endpoints.
* **Voiceover:**
  > "CLOUD-96 builds upon the open schema of Spotify Backstage, but replaces static declarations with automated derivation and runtime triangulation. O2 derives components directly from raw deployment manifests and commit history, quarantining syntax errors. O3 monitors ingress HTTP traffic, container replica discovery, and heartbeat liveness to detect ghost services. O4 checks the corporate directory through a circuit-broken client to detect departed owners, automatically recommending ranked successors."

---

### [01:30–02:30] Scene 1: Departed Owner Detection & Successor Suggestion
* **Visual:** Split screen: Terminal running `curl` on left, React UI on right showing the catalogue updating.
* **Action:**
  1. Inspect `svc-003` owned by departed engineer `carol@example.org`.
  2. UI highlights service row with amber `ORPHANED` badge and warning banner.
  3. Modal displays ranked successor recommendation based on dominant secondary commit share (`lead-payments@example.org`).
* **Voiceover:**
  > "When Carol's departure is recorded in the directory, CLOUD-96 detects the state change immediately. The service is flagged ORPHANED with a clear diagnostic explanation, and the system recommends the next active contributor with highest git commit share as the successor."

---

### [02:30–03:30] Scene 2: Ghost Service Detection & Noise Resilience
* **Visual:** Terminal and UI showing decommissioned service `svc-012` alongside noisy active service `svc-005`.
* **Action:**
  1. Inspect `svc-012`: pods = 0, ingress QPS = 0.0 → flagged `STALE` with 0.99 confidence.
  2. Inspect `svc-005`: intermittent heartbeat probe failure, but active traffic (45 req/s) and healthy pods (2) → stays `ACTIVE` with sensor warning.
* **Voiceover:**
  > "Notice service 12: its deployment YAML remains in the repository, but its runtime pods are gone and HTTP ingress has drained to zero. CLOUD-96 flags it as STALE with 99 percent confidence. In contrast, service 5 experiences transient heartbeat flapping, but active traffic proves it is alive. Triangulation prevents the alert fatigue common in naive monitoring tools."

---

### [03:30–04:15] Scene 3: Fault Injection, Circuit Breakers & Degraded Mode
* **Visual:** Terminal demonstrating simulated directory outage and recovery.
* **Action:**
  1. Simulate directory network partition.
  2. 3-strike circuit breaker trips into `OPEN` state.
  3. API serves safe `UNKNOWN` status with cached answers and degraded mode warning headers.
  4. Restore directory network and observe automatic circuit recovery to `CLOSED`.
* **Voiceover:**
  > "Resilience is critical. When the directory service goes down, CLOUD-96's circuit breaker trips after three failures, preventing thread pool exhaustion. The system enters degraded mode, serving safe fail-closed answers with diagnostic notices until connectivity recovers."

---

### [04:15–05:00] Scene 4: Frozen Acceptance Suite Verification & Conclusion
* **Visual:** Terminal executing `pytest acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py` showing all 19 tests passing green, followed by the KPI comparison table.
* **Voiceover:**
  > "Every metric is verified against an independent, frozen acceptance partition over a 180-day operational timeline. CLOUD-96 achieves 84.17 percent accuracy over time—a five percentage point lift over the baseline—with sub-millisecond in-process evaluation and zero errors under 50 requests per second load. CLOUD-96 proves that developer portals can stay accurate, fresh, and trustworthy without manual upkeep. Thank you."
