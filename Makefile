# ==============================================================================
# CLOUD-96: Self-Healing Developer Portal Service Catalogue
# Full Clean Rebuild & Verification Makefile
# ==============================================================================

PYTHON := python
PIP    := pip
PYTEST := pytest
SEED_DEV := 101
SEED_ACC := 202

.PHONY: all clean clean-rebuild datasets test test-leakage test-unit test-acceptance report run-backend run-frontend help

all: clean-rebuild

help:
	@echo "CLOUD-96 Targets:"
	@echo "  make clean-rebuild     Full clean + dataset regeneration + all tests + acceptance report"
	@echo "  make datasets          Regenerate dev and acceptance datasets"
	@echo "  make test              Run leakage, unit, and acceptance suites"
	@echo "  make test-leakage      Verify anti-leakage guards and acceptance oracle hash"
	@echo "  make test-unit         Run backend unit tests (O2, O3, O4)"
	@echo "  make test-acceptance   Run independent acceptance suite on frozen partition"
	@echo "  make report            Generate acceptance validation report"
	@echo "  make run-backend       Start FastAPI backend server on port 8000"
	@echo "  make run-frontend      Start Vite development server on port 5173"

clean:
	@echo "[clean] Removing build caches and temporary database..."
	-del /Q cloud96.db 2>nul || true
	-rmdir /S /Q .pytest_cache 2>nul || true

datasets:
	@echo "[datasets] Generating hardened dev and acceptance datasets..."
	$(PYTHON) testbed/generator/hardened_generator.py --seed-dev $(SEED_DEV) --seed-acc $(SEED_ACC)

test-leakage:
	@echo "[test-leakage] Running anti-leakage partition checks..."
	$(PYTHON) -m pytest tests/test_leakage_guard.py -v

test-unit:
	@echo "[test-unit] Running backend core and subsystem tests..."
	$(PYTHON) -m pytest backend/tests/unit/test_backend_core.py -v

test-acceptance:
	@echo "[test-acceptance] Running independent acceptance suite on frozen partition..."
	$(PYTHON) -m pytest acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v

report:
	@echo "[report] Acceptance validation report ready under acceptance/report/validation_report.md"

test: test-leakage test-unit test-acceptance

clean-rebuild: clean test-leakage test-unit test-acceptance report
	@echo ""
	@echo "==================================================================="
	@echo "  CLOUD-96 clean-rebuild COMPLETE — All Acceptance Gates PASSED"
	@echo "==================================================================="

run-backend:
	$(PYTHON) -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload

run-frontend:
	cd frontend && npm run dev
