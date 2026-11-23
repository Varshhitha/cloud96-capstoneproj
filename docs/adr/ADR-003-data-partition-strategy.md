# ADR-003: Dual-Partition Data & Anti-Leakage Strategy
**Status:** ACCEPTED  
**Date:** 2026-11-22  

### Context
Standard ML and evaluation benchmarks suffer from data contamination and evaluation leakage when models are tuned on the same data partitions used for final reporting.

### Decision
1. **Independent Seed Partitions:** The generator produces two totally independent datasets:
   * **`dev` partition** (Seed A = 101): 60 services, 25 people, 180 days. Used exclusively for developer exploration, parameter tuning, baseline measurement, and cross-validation.
   * **`acceptance` partition** (Seed B = 202): 60 services, 25 people, 180 days. Strictly frozen.
2. **Cryptographic Sealing:** The acceptance oracle and raw fixtures are hashed using SHA-256 and committed to `docs/evidence-manifest.csv`.
3. **Automated Leakage Guard:** `tests/test_leakage_guard.py` runs in CI and fails if any file under `backend/` or `src/` references the string `acceptance` or imports from the oracle.
4. **One-Time Acceptance Execution:** The acceptance evaluation runner (`make acceptance`) is executed only once at the conclusion of all tuning.
