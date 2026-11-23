# CLOUD-96 System & Validation Architecture Diagrams

## 1. System Runtime Architecture (Mermaid)

```mermaid
flowchart TD
    subgraph Client["Presentation Layer (frontend/)"]
        UI["React 18 + Vite + TS SPA"]
        Dashboard["Staleness & Ownership Dashboard"]
        Operator["Operator Reconciler Console"]
        UI --> Dashboard
        UI --> Operator
    end

    subgraph Backend["Core Platform (backend/app/)"]
        API["FastAPI REST Router (/entities, /health, /metrics)"]
        Auth["JWT / API Key Guard"]
        
        subgraph Subsystems["Core Engines"]
            O2["O2 Reference Derivation (app/derivation)"]
            O3["O3 Stale Service Detector (app/staleness)"]
            O4["O4 Ownership Reconciler (app/ownership)"]
        end
        
        Store[("SQLAlchemy 2 Relational Store\nEntities | Checkpoints | Audit")]
        Quarantine[("Quarantine Storage\nMalformed Inputs")]
        
        API --> Auth
        Auth --> Subsystems
        Subsystems --> Store
        Subsystems --> Quarantine
    end

    subgraph External["External Environment & Feeds"]
        GitRepo["Git Repos (git logs, CODEOWNERS)"]
        K8s["Cluster Manifests (deployments, ingress)"]
        Tele["Runtime Telemetry (Heartbeats, Ingress QPS)"]
        MockDir["Mock Directory Service (HR / LDAP)"]
    end

    Client -->|HTTP / JSON REST| API
    O2 -->|Ingest Raw| GitRepo
    O2 -->|Ingest Raw| K8s
    O3 -->|Stream Signals| Tele
    O4 -->|Query with Circuit Breaker| MockDir
```

---

## 2. Independent Acceptance & Validation Architecture (Mermaid)

```mermaid
flowchart LR
    subgraph Testbed["Testbed Simulator (testbed/)"]
        Gen["Seeded Generator (180 Days)"]
        Noise["Noise Engine (Flapping, renames, departures)"]
        Gen --> Noise
        Noise --> DevSet[("dev/ dataset (Seed A=101)")]
        Noise --> AccSet[("acceptance/ dataset (Seed B=202 - FROZEN)")]
    end

    subgraph Evaluation["Acceptance Harness (acceptance/)"]
        Oracle["Independent Ground Truth Oracle"]
        Runners["AC-1..4 Condition Runners"]
        KPICalc["KPI-1..6 Calculators"]
        NegTests["NT-1..5 Fault Campaigns"]
        
        AccSet -.->|Strictly Read Only| Oracle
        AccSet -.->|Evaluation Feed| Runners
        Runners --> KPICalc
        Runners --> NegTests
    end

    subgraph Output["Evidence & Verification"]
        Results["acceptance/results/"]
        Report["acceptance/report/validation_report.md"]
        Trace["docs/traceability.csv"]
        KPICalc --> Results
        NegTests --> Results
        Results --> Report
        Report --> Trace
    end
```
