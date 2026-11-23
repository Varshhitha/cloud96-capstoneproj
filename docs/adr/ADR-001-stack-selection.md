# ADR-001: Architecture & Technology Stack Selection
**Status:** ACCEPTED  
**Date:** 2026-11-22  

### Context
CLOUD-96 requires a complete, operable developer portal system comprising a resilient backend service, an operator dashboard frontend, and a standalone testbed simulation environment.

### Decision
1. **Backend:** Python 3.11 with **FastAPI**, **SQLAlchemy 2.0**, and **pydantic-settings**.
   * *Rationale:* FastAPI provides native async performance, OpenAPI export, and type safety. SQLAlchemy 2.0 enables reliable schema migration and atomic checkpoint transactions.
2. **Frontend:** **React 18** with **Vite**, **TypeScript**, and **Tailwind CSS**.
   * *Rationale:* Strict decoupling from backend via HTTP REST API. Vite enables rapid bundle building and clean containerization.
3. **Database:** SQLite for local/testbed deterministic reproducibility; PostgreSQL driver supported via standard connection string.
4. **Testbed & Acceptance:** Pure-Python deterministic generator and runner requiring zero mandatory external Docker dependencies for local evaluation, with optional docker-compose configuration.

### Consequences
* Requires clean separation between backend models and frontend client contracts.
* Facilitates sub-millisecond local unit and integration tests.
