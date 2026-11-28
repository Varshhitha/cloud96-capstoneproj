# Test Execution Summary — Continuum Developer Portal (CLOUD-96)

**Execution Date:** 2026-11-25  
**Workspace:** `d:\NOV24P\Mithin Capstone`  
**Environment:** Windows 11 (`10.0.26200`), Python `3.12.10` (isolated virtual environment), Node.js `v22.12.0`  

---

## 1. Summary Matrix of Executed Checks

| Check / Suite | Command Executed | Total | Passed | Failed | Blocked / Error | Status | Evidence Log |
|---|---|---:|---:|---:|---:|---|---|
| **Primary CLOUD-96 Suite** (Leakage, Unit, Acceptance, Negative) | `python -m pytest tests/test_leakage_guard.py backend/tests/unit/test_backend_core.py acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v --tb=short` | 20 | 20 | 0 | 0 | **PASS** | `documentation_assets/pytest_core_acceptance.log` |
| **Legacy `src/` Suite (4 runnable files)** | `python -m pytest tests/test_o2_baseline.py tests/test_o3_design.py tests/test_integration.py tests/acceptance/test_kpi_acceptance.py -v --tb=short` | 38 | 38 | 0 | 0 | **PASS** | `documentation_assets/pytest_legacy_4files.log` |
| **Legacy Derivation Test (`tests/test_o2_derivation.py`)** | `python -m pytest tests/test_o2_derivation.py -v` | 3 | 0 | 0 | 1 collection error | **ERROR (Collection)** | `documentation_assets/pytest_legacy_src.log` |
| **Frontend Component Tests (Vitest)** | `npm test` (in `frontend/`) | 2 | 2 | 0 | 0 | **PASS** | `documentation_assets/frontend_vitest.log` |
| **Frontend TypeScript + Vite Build** | `npm run build` (`tsc && vite build` in `frontend/`) | 1 | 0 | 1 | 0 | **FAIL (8 TS6133 errors)** | `documentation_assets/frontend_build.log` |
| **Playwright E2E Suite** | `python acceptance/kpi/run_e2e_screenshots.py` (`npx.cmd playwright test`) | 1 | 0 | 0 | 1 | **BLOCKED** | `documentation_assets/playwright_e2e.log` |
| **Ruff Static Linter (Repo-wide)** | `python -m ruff check backend/ src/ testbed/ acceptance/ tests/` | 118 findings | — | — | — | **FAIL (118 lints)** | `documentation_assets/ruff_check.log` |
| **Ruff Static Linter (`backend/` only)** | `python -m ruff check backend/` | 32 findings | — | — | — | **FAIL (32 lints)** | `documentation_assets/ruff_backend.log` |
| **Mypy Type Checker (`backend/`)** | `python -m mypy backend/ --ignore-missing-imports` | — | — | — | 1 module resolution error | **ERROR** | `documentation_assets/mypy_backend.log` |
| **Mypy Type Checker (`--explicit-package-bases`)** | `python -m mypy --explicit-package-bases backend/ --ignore-missing-imports` | 10 files | 9 clean | 1 file (13 errors) | 0 | **FAIL (13 SQLAlchemy Column errors)** | `documentation_assets/mypy_explicit.log` |
| **REST API & SQLite Smoke Verification** | Custom `TestClient` + live Uvicorn (`127.0.0.1:8019`) smoke verification | 19 checks | 19 | 0 | 0 | **PASS** | `documentation_assets/api_smoke_test.log`, `live_http_and_fixtures.log` |
| **Cohen's Kappa Human Rater Check** | `python acceptance/raters/kappa_calculator.py --rater1 acceptance/raters/kpi1_rater1_template.csv --rater2 acceptance/raters/kpi1_rater2_template.csv` | 1 | — | — | — | **AWAITING_HUMAN_RATINGS** | `documentation_assets/kappa_check.log` |

---

## 2. Primary Suite Outcomes (20/20 Passed in 10.46s)

1. **`tests/test_leakage_guard.py` (3/3 PASS):**
   - `test_no_acceptance_partition_leakage_in_backend_or_src`: Zero references to `fixtures/acceptance` or `ground_truth_oracle` inside `backend/` or `src/`.
   - `test_acceptance_oracle_hash_integrity`: Verified `fixtures/acceptance/ground_truth_oracle.json` SHA-256 matches `721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA`.
   - `test_determinism_same_seed_same_hash`: Verified bit-for-bit identical oracle hashes across two independent runs with `seed=999`.
2. **`backend/tests/unit/test_backend_core.py` (4/4 PASS):**
   - `test_deriver_quarantines_malformed_yaml`: Quarantined malformed YAML manifests without crashing.
   - `test_staleness_detector_triangulates_ghost_services`: Confirmed `STALE` (`confidence >= 0.90`) on zero pods/QPS and `ACTIVE` on flapping heartbeat with live pods/traffic.
   - `test_ownership_checker_identifies_departed_and_suggests_successor`: Verified `DEPARTED` detection and successor recommendation.
   - `test_backend_api_health_and_entities_flow`: Verified `POST /ingest?day_index=150`, `GET /health`, and `GET /entities` schema guarantees.
3. **`acceptance/runners/test_acceptance_suite.py` (6/6 PASS):**
   - Verified `KPI-1` (`96.94` vs `76.85`, `+20.09` pts; provisional automated pre-score), `KPI-2` (`86.47%` vs `80.06%`, `+6.41 pp`, 95% cluster bootstrap CI `[84.36%, 88.40%]`, 5-seed spread `[+3.40 pp, +11.54 pp]`), `KPI-3` (`95.21` vs `57.75`, `+37.46` pts; provisional automated pre-score), `KPI-4` (`77.20%` vs `32.00%`, `+45.20 pp` across 250 fault events), `KPI-5` (`0.00%` vs `78.60%` error rate at 50 req/s open-loop load for 60s), and `KPI-6` (`17.80 ms` vs `82.25 ms` O2-raw `p95`, ceiling `65.80 ms`).
4. **`acceptance/negative_tests/test_negative_suite.py` (7/7 PASS):**
   - Verified `NT-1` through `NT-5`, `NT-X1`, and `NT-X2`.

---

## 3. Observed Failures, Errors, Warnings, and Environment Limitations

1. **Frontend Build Failure (`npm run build` / `tsc`):** Failed with 8 `TS6133` (`noUnusedLocals: true` in `frontend/tsconfig.json`) errors due to unused `React` import in `frontend/src/App.tsx` (line 1) and unused icon imports (`Server`, `Activity`, `UserCheck`, `CheckCircle2`, `AlertTriangle`, `ExternalLink`) and `isOrphaned` variable in `frontend/src/components/EntityModal.tsx` (lines 2, 12).
2. **Playwright E2E Blocked:** `acceptance/kpi/run_e2e_screenshots.py` exited with code 1 because the Playwright Chromium headless binary (`chromium_headless_shell-1255\chrome-headless-shell-win64\chrome-headless-shell.exe`) is not installed under `C:\Users\Nagendra\AppData\Local\ms-playwright\`. Pre-existing Playwright PNG screenshots (`docs/screenshots/shot-01..04.png`) remain on disk.
3. **Legacy `tests/test_o2_derivation.py` Collection Error:** Fails during pytest collection with `ModuleNotFoundError: No module named 'src.simulator'` because `src/simulator/rubric_evaluator.py` was removed/superseded during the post-audit refactor.
4. **Ruff & Mypy Findings:** `ruff check` reported 118 lint findings across Python modules (32 in `backend/`, mainly import sorting `I001`, unused imports `F401`, and blind exception catches `BLE001`). Bare `mypy backend/` failed with duplicate module resolution for `config.py`; with `--explicit-package-bases`, 9 of 10 files passed cleanly and `backend/app/api/v1/router.py` reported 13 SQLAlchemy `Column[...]` assignment typing mismatches.
5. **Runtime Warnings:** `pytest-asyncio` emitted `PytestDeprecationWarning` (`asyncio_default_fixture_loop_scope` unset); `FastAPI TestClient` emitted `StarletteDeprecationWarning`; legacy `tests/test_o3_design.py` emitted 4 `scikit-learn` `UserWarning` messages (`least populated class in y has only 4 members, which is less than n_splits=5`).
6. **Human Rater Verification Pending:** `acceptance/raters/kpi1_rater*.csv` and `kpi3_rater*.csv` are unpopulated templates (`AWAITING_HUMAN_RATINGS`).
