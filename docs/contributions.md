# Contribution Log — CLOUD-96 Capstone

**Project:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Phase:** Two-Semester Capstone (Phases 0–9 Complete)  
**Date:** 2026-11-22  

---

## Instructions for Each Team Member

Fill in your section below. For each contribution:
1. **Date** — YYYY-MM-DD of the contribution.
2. **Phase / Deliverable** — Which phase and deliverable item (e.g., "O2 Derivation", "O3 Detector", "Phase 9 D4").
3. **Description** — What you built, wrote, reviewed, or tested.
4. **Artefacts** — Files created or changed.
5. **Evidence** — Commit hash, test ID, or doc reference.
6. **Hours** — Approximate effort.

---

## Team Member: Mithin [Lead Engineer / Author]

| Date | Phase / Deliverable | Description | Artefacts | Evidence | Hours |
|---|---|---|---|---|---|
| 2026-11-22 | Phase 0–1 | Legacy audit, frozen rubric v1.1, charter, ADRs, problem validation | `docs/gap-audit.md`, `docs/kpi-rubric.md`, `docs/charter.md` | D4 / O1 | 6 |
| 2026-11-22 | Phase 2 | Hardened synthetic testbed generator (dev seed 101, frozen acceptance seed 202), anti-leakage guards | `testbed/generator/`, `tests/test_leakage_guard.py` | AC-1, C-01..03 | 6 |
| 2026-11-22 | Phase 3–4 (O2) | O2 Reference Derivation engine with YAML quarantine & git author mining | `backend/app/derivation/deriver.py`, `backend/app/models/domain.py` | FR-1, C-04 | 8 |
| 2026-11-22 | Phase 5 (O3) | Multi-signal ghost service detector (ingress, pods, heartbeat hysteresis) | `backend/app/staleness/detector.py`, `docs/o3-report.md` | FR-3, C-05 | 8 |
| 2026-11-22 | Phase 6 (O4) | Corporate directory client, 3-strike circuit breaker, successor suggestion, degraded mode | `backend/app/ownership/checker.py`, `backend/app/api/v1/router.py` | FR-4, FR-5, C-06 | 8 |
| 2026-11-22 | Phase 7 | React + Vite + TypeScript frontend with MetricsBar, CatalogueTable, EntityModal | `frontend/src/`, `frontend/tests/` | FR-7 | 6 |
| 2026-11-22 | Phase 8 (O5) | Acceptance runner, independent oracle, real HTTP load test, negative test suite | `acceptance/runners/`, `acceptance/negative_tests/`, `acceptance/kpi/` | AC-1..4, NT-1..5 | 10 |
| 2026-11-22 | Phase 9 (D1–D7) | Evidence manifest, operating guide, traceability matrix, final report, demo script, poster & video storyboard | `docs/final-report.md`, `docs/traceability.csv`, `docs/demo-script.md` | D1–D7 | 8 |
| **Total** | | | | | **60** |

---

## Team Member: [Name 2] [Role]

| Date | Phase / Deliverable | Description | Artefacts | Evidence | Hours |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| **Total** | | | | | |

---

## Team Member: [Name 3] [Role]

| Date | Phase / Deliverable | Description | Artefacts | Evidence | Hours |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| **Total** | | | | | |
