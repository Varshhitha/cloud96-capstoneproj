# Installation Guide — CLOUD-96

**System:** CLOUD-96: Developer Portal Catalogues That Stay Accurate Without Manual Upkeep  
**Version:** 2.0.0 · **Date:** 2026-11-22 · **Author:** Mithin  

---

## 1. System Requirements

| Component | Minimum Specification | Recommended Specification |
|---|---|---|
| **CPU** | 1 Core (x86_64 or ARM64) | 2+ Cores |
| **RAM** | 512 MB | 2 GB |
| **Disk** | 500 MB free space | 1 GB SSD |
| **Operating System** | Windows 10/11, Ubuntu 22.04+, macOS 12+ | Windows 11 / Linux |
| **Python** | 3.11.0+ | Python 3.11 or 3.14 |
| **Node.js** | 18.0.0+ | Node.js 20 LTS |

---

## 2. Fresh Installation Steps

### Step 1: Clone Repository
```bash
git clone <repository_url> cloud96
cd cloud96
```

### Step 2: Set Up Python Virtual Environment
```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Backend Dependencies
```bash
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

### Step 4: Initialize SQLite Database
The SQLite database (`cloud96.db`) is automatically initialized on backend startup, or can be explicitly initialized using:
```bash
python -c "from backend.app.models.domain import Base; from backend.app.db.session import engine; Base.metadata.create_all(bind=engine); print('Database schema created.')"
```

### Step 5: Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

---

## 3. Running the System

### Start Backend Server
```bash
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
* **REST API:** `http://localhost:8000`
* **Swagger OpenAPI Docs:** `http://localhost:8000/docs`
* **Health Check:** `http://localhost:8000/health`

### Start Frontend UI
```bash
cd frontend
npm run dev
```
* **Web UI:** `http://localhost:5173`

---

## 4. Validating the Installation

Execute the test suites to ensure all 19 automated tests pass:
```bash
python -m pytest tests/test_leakage_guard.py backend/tests/unit/test_backend_core.py acceptance/runners/test_acceptance_suite.py acceptance/negative_tests/test_negative_suite.py -v
```
