# Hardware & Resource Envelope Specification

**System Environment:** CLOUD-96 Verification Host  
**Date:** 2026-11-22  
**Purpose:** Ensure identical versions, workload, hardware, and resource limits for reference (O2) and final comparisons.

---

## 1. Operating Environment & Hardware Limits
* **Host Operating System:** Microsoft Windows 11 Pro (10.0.26300)
* **Processor Architecture:** x86_64 AMD64
* **Assigned CPU Allocation:** 1 pinned logical core equivalent for benchmark routines
* **Memory Budget (RAM Envelope):** 512 MB ceiling for Python runtime
* **Clock Mechanism:** Monotonic clock (`time.monotonic()`) exclusively for latency evaluation

---

## 2. Software & Tooling Versions
* **Python Runtime:** Python 3.14.7 (Standard library + pinned packages)
* **Web Framework:** FastAPI 0.165.0, Starlette 1.10.0
* **Relational ORM:** SQLAlchemy 2.1.9
* **Data Validation:** Pydantic 2.14.4, Pydantic-Settings 2.16.3
* **HTTP Network Client:** HTTPX 0.28.1, AnyIO 4.16.0
* **Test Harness:** Pytest 9.2.0, Pytest-Asyncio 1.5.0
* **Node.js Environment:** Node.js v20.14.0, npm 10.7.0

---

## 3. Container Specification
* **Base Image (Pinned by SHA256 Digest):** `python:3.11.9-slim@sha256:b4b5a24e7b6c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7`
* **Package Enforcement:** `pip install --require-hashes -r requirements.lock`
