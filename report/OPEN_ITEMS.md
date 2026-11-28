# Open Items, Pending Confirmations & Proposed Changes — CLOUD-96

This register records every unconfirmed team/academic detail, human-agency gate item, repository discrepancy, and non-executed proposed code fix. Per project rules, no repository source code was modified during report generation.

---

## 1. Team & Academic Metadata Placeholders (`[TO CONFIRM: ...]`)

| Placeholder Tag in Report | Context / Location | Required Action |
|---|---|---|
| `[TO CONFIRM: Mithin University ID]` | Cover, Inner Title, Declaration, Certificate, Team Contributions, Section 1.1 | Provide Mithin's official KL University registration/ID number. |
| `[TO CONFIRM: Member 2 Name]` / `[TO CONFIRM: Member 2 ID]` | Cover, Inner Title, Declaration, Certificate, Team Contributions, Section 1.1 | Provide Member 2's full name and University ID (omitted from `INDIVIDUAL` copy). |
| `[TO CONFIRM: Member 3 Name]` / `[TO CONFIRM: Member 3 ID]` | Cover, Inner Title, Declaration, Certificate, Team Contributions, Section 1.1 | Provide Member 3's full name and University ID (omitted from `INDIVIDUAL` copy). |
| `[TO CONFIRM: Member 2 contribution]` / `[TO CONFIRM: Member 3 contribution]` / `[TO CONFIRM: final split]` | Team Contributions & Chapter 9.5 | Provide verified per-member contributions (`docs/contributions.md` has blank tables for Members 2 and 3). |
| `[TO CONFIRM: Guide Name, Designation, Emp. ID]` | Cover, Inner Title, Declaration, Certificate, Acknowledgements, Section 1.1 | Provide Faculty Guide's name, designation, and Employee ID. |
| `[TO CONFIRM: Department of Computer Science and Engineering]` | Cover, Inner Title, Section 1.1 | Confirm Department name (currently set to Department of Computer Science and Engineering). |
| `[TO CONFIRM: Batch/Team No.]` | Cover Identity Box, Section 1.1 | Provide official batch / team number. |
| `[TO CONFIRM: Dominant Specialization]` | Section 1.1 | Provide dominant B.Tech CSE specialization. |
| `[TO CONFIRM: AI Tool / Model Used]` (and Purpose, Section, Verification) | Front Matter Part 2 (Responsible AI-Tool Disclosure) | Fill per-member AI tool disclosures (not provided in repo or user prompt). |
| `[TO CONFIRM: G0/R1/PDR/CDR/Final Defence Date & Sign-off]` | Chapter 9.2 (Table 12) | Fill official review-gate approval dates and faculty/jury sign-offs. |
| `[TO CONFIRM: Student Name]` / `[TO CONFIRM: University ID]` | `INDIVIDUAL` copy Cover, Inner Title, Section 1.1 | Fill single student's name and ID on the individual submission copy. |

---

## 2. Human-Agency Items & Release Tagging

1. **KPI-1 & KPI-3 Two-Rater Cohen's Kappa (`acceptance/raters/`):** Templates `kpi1_rater1_template.csv`, `kpi1_rater2_template.csv`, `kpi3_rater1_template.csv`, and `kpi3_rater2_template.csv` are blank (`kappa_calculator.py` returns `AWAITING_HUMAN_RATINGS`). KPI-1 (`96.94`) and KPI-3 (`95.21`) remain provisional automated pre-scores until two independent human raters complete evaluation (`kappa >= 0.85`).
2. **Signed Problem-Validation Record (`docs/problem-validation.md`):** Stakeholder signature block remains unsigned.
3. **Local Release Tag (`v1.0.0`):** No git tag was created or pushed; awaiting explicit user confirmation before creating a local release tag.

---

## 3. Repository vs. Documentation Discrepancies Observed

| Discrepancy | Observed in Existing Docs / Scripts | Observed in Repository / Fresh Runs |
|---|---|---|
| **Frozen Acceptance Seed & Hash** | `acceptance/results/run-log.json` records `frozen_acceptance_seed: 202` and `93AB1753...`; `ADR-003` and `Makefile` mention `202`. | Actual frozen `fixtures/acceptance/` partition was generated with Seed `999` (`721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA`), matching `test_leakage_guard.py`, `kpi2_accuracy.json`, and `docs/evidence-manifest.csv`. |
| **KPI-4 Unexpected Fault Counts** | `acceptance/report/validation_report.md` lists `26/26/26/25/25` events (`DISK_FULL 34.62%`, `CLOCK_SKEW 76.92%`, `OUT_OF_ORDER 100%`). | Running `fault_campaign.py` (Seed 505) and `kpi4_recovery.json` produce `CORRUPTED_DB=28 (0.00%)`, `DISK_FULL=37 (45.95%)`, `CLOCK_SKEW=33 (75.76%)`, `SIMULTANEOUS_BLACKOUT=13 (100.00%)`, `OUT_OF_ORDER=17 (94.12%)`. |
| **KPI-5 & KPI-6 Live Measurements** | Committed JSONs report `78.60%` O2-raw error rate (`2,358/3,000`) and `17.80 ms` vs `82.25 ms` p95. | Fresh live run on `2026-11-25` measured `89.13%` O2-raw error rate (`2,674/3,000` failed) vs `0.00%` Final, and `16.0 ms` Final p95 vs `62.0 ms` O2-raw p95 (ceiling `49.6 ms`; Windows `time.monotonic()` 15.625 ms tick granularity). `http_load_test.py` also hardcodes a `"tie"` `status_note` even when `tie_observed` is `false`. |
| **O3 Ablation Script vs. JSON** | `acceptance/kpi/o3_ablation_sensitivity.py` hardcodes summary prose claiming `89.81%` accuracy and `0.00%` FPR (`key_findings` and `insights`). | Computed values in `ablation.json` are `83.72%` (`13.08% FPR`, `3.21% FNR`) for 3-snapshot weekly hysteresis, `87.12%` without smoothing, and `86.79%` for naive heartbeat. |
| **KPI-1 / KPI-3 Script Hardcodes** | `rubric_scorer.py` `discrimination_note` cites `94.62 vs 57.50 (+37.12)`; `kpi1_stale_rubric.json` labels `n=45` active / `n=15` ghost. | Computed Seed 999 scores are `96.94 vs 76.85` (KPI-1) and `95.21 vs 57.75` (KPI-3); Seed 999 oracle actually has `42` active and `18` ghost services. |
| **O3 Hysteresis Implementation** | `backend/app/staleness/detector.py` docstring describes a "3-day observation window". | `StaleServiceDetector.assess()` is stateless per call (rejecting probe flaps via pod/QPS corroboration). |
| **FR-5 API & Operating Guide Paths** | `docs/requirements.md` FR-5 lists `/people`, `/teams`, `/config`; `docs/operating-guide.md` cites `backend/requirements.txt`, `backend.app.workers.ingest_worker`, and "19 automated tests". | `router.py` implements 10 app routes (+4 OpenAPI/docs routes), omitting `/people`, `/teams`, `/config`; root `requirements.txt` is used; `ingest_worker` does not exist; primary pytest suite has 20 tests. |
| **Mock Directory Startup** | Starting `uvicorn testbed.mock_directory.service:app` directly leaves `_employees` empty (`{}`). | `load_directory_data('fixtures/dev/directory_export.json')` must be called at startup for non-404 user lookups. |
| **Runtime Environment Versions** | `docs/resource-envelope.md` cites `Python 3.14.7`, `Node.js v20.14.0`; `Capstone_Project_Documentation.docx` has 16 numbered tables + 6 listing boxes = 22 tables. | Current verification host runs `Python 3.12.10` and `Node.js v22.12.0`; `docker/Dockerfile` pins `python:3.11.9-slim`. |

---

## 4. Proposed Code / Config Fixes (Waiting for User Approval — Not Applied)

1. **Fix 8 `TS6133` errors in `frontend/`:** Remove unused `React` import in `frontend/src/App.tsx` and unused Lucide imports + `isOrphaned` in `frontend/src/components/EntityModal.tsx` so `npm run build` succeeds.
2. **Fix `sys.path` in acceptance scripts:** Add `PROJECT_ROOT` to `sys.path` in `acceptance/kpi/kpi2_cluster_bootstrap.py` and `acceptance/kpi/rubric_scorer.py` so they run without `PYTHONPATH=.`.
3. **Fix hardcoded prose in `o3_ablation_sensitivity.py`, `rubric_scorer.py`, and `http_load_test.py`:** Compute `key_findings`, `discrimination_note`, and `status_note` dynamically from measured outputs, and use `time.perf_counter()` for sub-15 ms socket latency resolution on Windows.
4. **Return Prometheus `text/plain` on `GET /metrics`:** Wrap `/metrics` return in `fastapi.responses.PlainTextResponse(..., media_type="text/plain; version=0.0.4")`.
5. **Fix `EntityModal.tsx` & Audit Persistence:** Replace `alert()` stub on `#fix-owner-btn` with a backend `PATCH /entities/{id}/owner` endpoint; populate `audit_events`, `evidences`, and deduplicated `quarantine_records` in `/ingest`.
6. **Resolve Mypy & Ruff findings + enforce API auth:** Use SQLAlchemy 2.0 `Mapped[...]` / `mapped_column(...)` annotations in `models/domain.py` to clear the 13 Mypy errors in `router.py`, enforce `CLOUD96_API_KEY_SECRET` / `CLOUD96_ADMIN_API_KEY` on mutating endpoints, and install Playwright Chromium (`npx playwright install chromium`).
