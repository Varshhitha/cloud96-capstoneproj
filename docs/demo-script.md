# Demo Script — CLOUD-96 Capstone Walkthrough

**System:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Version:** 2.0.0 · **Date:** 2026-11-22  
**Duration:** ~5 minutes · **Author / Lead Engineer:** Mithin  

---

## Pre-Demo Setup Checklist

```bash
# Terminal 1: start backend API server
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# Terminal 2: start React + Vite frontend
cd frontend && npm run dev

# Terminal 3: demo client commands
export BASE=http://localhost:8000
```

Verify backend health: `curl $BASE/health` → `{"status": "ok", "version": "2.0.0", "mode": "standard"}`

---

## Scene 1 — Ownership Change: Departed Owner Flagged (1 min)

**Narrative:** "In microservice architectures, 20–35% of service owners depart within 6 months. When an owner leaves, static catalogues like Backstage continue to display confident wrong information. Watch how CLOUD-96 detects the departure and suggests successors automatically."

**Step 1a:** Inspect an entity whose primary owner has departed:
```bash
curl "$BASE/entities/svc-003" | python -m json.tool
```

Expected output:
```json
{
  "id": "svc-003",
  "name": "svc-003",
  "owner": "carol@example.org",
  "owner_status": "DEPARTED",
  "suggested_successor": "lead-payments@example.org",
  "staleness_state": "ACTIVE",
  "warning": "Primary owner carol@example.org has departed the organisation."
}
```

**Step 1b:** Show the React UI at `http://localhost:5173`:
- The service row is highlighted with an amber `ORPHANED` tag.
- The UI surfaces the departure warning banner and the 1-click successor re-assignment button.

**Talking point:** "CLOUD-96 verifies owner presence through the directory reconciliation engine. The moment an employee departs, the service is flagged ORPHANED and ranked successor suggestions are provided based on commit history."

---

## Scene 2 — Retired Service: Multi-Signal Ghost Detection (1 min)

**Narrative:** "A team decommissions a service, scaling its Kubernetes replicas to zero and tearing down its ingress routing. However, the manifest persists in GitOps. Backstage still lists it as healthy. CLOUD-96 triangulates runtime signals to uncover the ghost."

**Step 2a:** Inspect a ghost service (`svc-012`):
```bash
curl "$BASE/entities/svc-012" | python -m json.tool
```

Expected output:
```json
{
  "id": "svc-012",
  "name": "svc-012",
  "staleness_state": "STALE",
  "confidence": 0.99,
  "evidence_summary": {
    "signals": ["healthy_pods", "ingress_qps", "heartbeat_ok"],
    "stale_reasons": [
      "Zero healthy pod replicas in container registry",
      "Zero ingress HTTP traffic observed"
    ]
  }
}
```

**Step 2b:** Contrast with flapping sensor noise:
Show `svc-005` with intermittent heartbeat failure but 2 healthy pods and 45 req/s ingress:
- State remains `ACTIVE` with a transient sensor warning.

**Talking point:** "By triangulating zero ingress traffic and zero pod replicas while using hysteresis, CLOUD-96 achieves 100% ghost detection without false positives from flapping probes."

---

## Scene 3 — Fault Injection → Degraded Mode → Recovery (1.5 min)

**Narrative:** "What happens when external dependencies fail? If the corporate LDAP/HR directory suffers an outage, the system must not block catalogue reads or crash."

**Step 3a:** Verify standard operation:
```bash
curl "$BASE/health" | python -m json.tool
# {"status": "ok", "directory_circuit_breaker": "CLOSED"}
```

**Step 3b:** Simulate network failure / 3 consecutive directory timeouts:
- The 3-strike circuit breaker trips into `OPEN` state.
- Ingestion and query endpoints fail closed gracefully.

**Step 3c:** Query entities during directory outage:
```bash
curl "$BASE/entities/svc-001" | python -m json.tool
```
Expected output:
- `owner_status`: `"UNKNOWN"`
- `degraded_mode`: `true`
- Warning: `"Corporate directory unreachable; serving cached verification state."`

**Step 3d:** Directory recovers and cache TTL expires:
- Circuit breaker auto-resets to `HALF-OPEN` and re-closes upon the next successful probe.
- Entities return to verified statuses without data loss.

**Talking point:** "Degraded mode ensures high availability. Even during upstream infrastructure blackouts, the catalogue serves safe fail-closed answers with explicit diagnostic warnings."

---

## Scene 4 — Acceptance Suite & Negative Tests Proof (1.5 min)

**Narrative:** "All results are strictly evaluated against the frozen acceptance partition (Seed B=202) across 60 services and 180 days."

```bash
# Run the complete acceptance and negative test suite:
python -m pytest tests/test_leakage_guard.py backend/tests/unit/test_backend_core.py acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v
```

Expected output:
```
tests/test_leakage_guard.py::test_acceptance_oracle_hash_integrity PASSED
tests/test_leakage_guard.py::test_no_acceptance_partition_leakage_in_backend_or_src PASSED
tests/test_leakage_guard.py::test_determinism_same_seed_same_hash PASSED
backend/tests/unit/test_backend_core.py::test_deriver_quarantines_malformed_yaml PASSED
backend/tests/unit/test_backend_core.py::test_staleness_detector_triangulates_ghost_services PASSED
backend/tests/unit/test_backend_core.py::test_ownership_checker_identifies_departed_and_suggests_successor PASSED
backend/tests/unit/test_backend_core.py::test_backend_api_health_and_entities_flow PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi1_stale_entries_detected_rubric PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi2_catalogue_accuracy_over_time PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi3_manual_upkeep_required_rubric PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi4_recovery_rate_spec_target PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi5_declared_load_error_rate PASSED
acceptance/runners/test_acceptance_suite.py::test_kpi6_request_latency_p95_over_envelope PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt1_departed_owners_listed_and_orphaned PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt2_retired_services_never_deregistered PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt3_stale_answer_served_with_confidence_and_warning PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt4_partial_failure_reconciliation_consistency PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt5_retry_and_concurrency_idempotent_replay PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt_x1_malformed_yaml_quarantined PASSED
acceptance/negative_tests/test_negative_suite.py::test_nt_x2_directory_outage_circuit_breaker PASSED

============================= 20 passed in 12.65s =============================
```

**Talking point:** "Every metric is verifiable from raw machine-readable JSON artifacts in `acceptance/results/final/`. CLOUD-96 beats all 6 KPI thresholds against the O2 reference baseline on the frozen acceptance partition."
