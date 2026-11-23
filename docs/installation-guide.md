# Installation Guide — SODS

**Version:** 1.0.0 · **Date:** 2026-11-22

---

## Prerequisites

| Requirement | Minimum version | Notes |
|---|---|---|
| Python | 3.11.9 | Exact version recommended for reproducibility |
| pip | 24.0 | `pip install --upgrade pip` |
| Git | 2.39 | For cloning |
| Docker | 24.0 | Optional; required for `make docker-build` |
| GNU Make | 4.3 | Windows: install via Chocolatey (`choco install make`) |

---

## Option A — Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/<org>/capstone-sods.git
cd capstone-sods
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install pinned dependencies

```bash
pip install --upgrade pip
pip install --require-hashes -r requirements.lock
```

> **Important:** Use `requirements.lock` (not `requirements.txt`) to ensure
> hash-verified, reproducible installation.

### 4. Verify installation

```bash
python -c "from src.o2_baseline.detector import run_baseline; print('O2 OK')"
python -c "from src.o3_design.detector import run_o3; print('O3 OK')"
```

### 5. Run the full test suite

```bash
make test
# or individually:
pytest tests/test_o2_baseline.py -v
pytest tests/test_o3_design.py -v
pytest tests/test_integration.py -v
pytest tests/acceptance/ -v
```

### 6. Start the API server

```bash
uvicorn src.integration.app:app --host 0.0.0.0 --port 8000 --reload
```

Navigate to: http://localhost:8000/docs (Swagger UI)

---

## Option B — Docker (Fully Reproducible)

### 1. Build the image

```bash
docker build -f docker/Dockerfile -t capstone-sods:latest .
```

The Dockerfile pins the Python base image by SHA256 digest for full reproducibility.

### 2. Run clean-rebuild inside Docker

```bash
docker run --rm capstone-sods:latest make clean-rebuild
```

This replicates the D1 clean-rebuild requirement: clean artefacts → install pinned
deps → run all test suites → generate evidence JSON.

### 3. Run the API server in Docker

```bash
docker run --rm -p 8000:8000 \
    -e FIXTURE_DIR=/app/fixtures \
    capstone-sods:latest \
    uvicorn src.integration.app:app --host 0.0.0.0 --port 8000
```

---

## Option C — make clean-rebuild (D1 Verification)

```bash
make clean-rebuild
```

This single command:

1. Removes all build artefacts (`__pycache__`, `.pytest_cache`, `reports/`)
2. Installs from `requirements.lock` with `--require-hashes`
3. Runs `test-o2`, `test-o3`, `test-integration`, `test-acceptance`
4. Generates `reports/acceptance-evidence.json`

**Expected final output:**
```
===================================================================
  clean-rebuild COMPLETE — see reports/acceptance-evidence.json
===================================================================
```

---

## Verifying Reproducibility

```bash
# Check seed used
grep SEED Makefile
# → SEED := 42

# Check Docker base digest
grep sha256 docker/Dockerfile
# → FROM python:3.11.9-slim@sha256:b4b5a24e...

# Check lockfile hashes present
grep "\-\-hash" requirements.lock | head -5
```

---

## Troubleshooting Installation

| Error | Cause | Fix |
|---|---|---|
| `HASH_MISMATCH` during pip install | `requirements.lock` tampered | Re-generate: `pip-compile --generate-hashes requirements.txt -o requirements.lock` |
| `ModuleNotFoundError: sklearn` | Venv not activated | `source .venv/bin/activate` |
| `FileNotFoundError: fixtures/...` | Wrong working directory | Run from repo root |
| `port 8000 already in use` | Another process on 8000 | `--port 8001` or kill existing process |
| `make: command not found` (Windows) | Make not installed | `choco install make` |
