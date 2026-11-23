# CLOUD-96 Risk Register

| Risk ID | Category | Description | Likelihood | Impact | Severity | Mitigation Strategy | Owner |
|---|---|---|---|---|---|---|---|
| **RSK-01** | Architecture | **Data Leakage into Core Subsystems:** Acceptance oracle referenced by detection code, invalidating benchmark. | Medium | Critical | **HIGH** | Strict anti-leakage CI unit test (`test_leakage_guard.py`) forbidding acceptance strings in `backend/` and `src/`. | Lead Eng |
| **RSK-02** | Operational | **Directory Sync Failure (LDAP / HR Down):** External corporate directory becomes unavailable during runtime check. | High | High | **HIGH** | O4 Degraded Mode: Circuit breaker trips after 3 timeouts; flags owners as `UNKNOWN` with age banner; caches last-known state. | Lead Eng |
| **RSK-03** | Algorithmic | **Flapping Heartbeats Inducing False Ghost Flags:** Transient network partition generates brief heartbeat dropout. | High | Medium | **MEDIUM** | O3 Multi-signal triangulation: requires corroboration from ingress QPS drop and registry state + 7-day hysteresis grace window. | Lead Eng |
| **RSK-04** | Data Integrity | **Corrupted / Malformed Input Crashing Ingest Pipeline:** Malformed K8s YAML or truncated git logs halt worker. | Medium | High | **HIGH** | FR-1 Quarantine table: unparseable files are logged to `quarantine_records` and skipped without aborting the ingest run. | Lead Eng |
| **RSK-05** | Performance | **$p_{95}$ Latency Exceeding Baseline Budget:** Complex signal aggregation causes response latency to spike under load. | Medium | High | **MEDIUM** | In-memory caching of derived signals, asynchronous background reconciliation worker, indexed SQLAlchemy queries. | Lead Eng |
| **RSK-06** | DevOps | **Unreproducible Container Build:** Dependency drift breaks fresh clean-rebuild in container. | Low | Critical | **HIGH** | Pinned lockfile (`requirements.lock`) with SHA256 hashes; Docker base image pinned by digest. | Lead Eng |
