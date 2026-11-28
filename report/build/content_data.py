"""
Data loader and structured report content for CLOUD-96 (TEAM and INDIVIDUAL variants).
All empirical numbers are loaded directly from report/evidence/raw_results/*.json
and verified command outputs captured on 2026-11-25.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"D:\NOV24P\Mithin Capstone")
RAW_DIR = ROOT / "report" / "evidence" / "raw_results"
ASSETS_DIR = ROOT / "report" / "assets"
EVIDENCE_DIR = ROOT / "report" / "evidence"


def load_raw_metrics() -> dict:
    return {
        "kpi1": json.loads((RAW_DIR / "kpi1_stale_rubric.json").read_text(encoding="utf-8")),
        "kpi2": json.loads((RAW_DIR / "kpi2_accuracy.json").read_text(encoding="utf-8")),
        "kpi3": json.loads((RAW_DIR / "kpi3_upkeep_rubric.json").read_text(encoding="utf-8")),
        "kpi4": json.loads((RAW_DIR / "kpi4_recovery.json").read_text(encoding="utf-8")),
        "kpi5": json.loads((RAW_DIR / "kpi5_load_test.json").read_text(encoding="utf-8")),
        "kpi6": json.loads((RAW_DIR / "kpi6_latency.json").read_text(encoding="utf-8")),
        "ablation": json.loads((RAW_DIR / "ablation.json").read_text(encoding="utf-8")),
        "sensitivity": json.loads((RAW_DIR / "sensitivity.json").read_text(encoding="utf-8")),
        "run_log": json.loads((RAW_DIR / "run-log.json").read_text(encoding="utf-8")),
    }


def get_team_context(variant: str = "TEAM") -> dict:
    is_ind = (variant == "INDIVIDUAL")
    members = [
        {
            "name": "Kouluri Mithin",
            "id": "2300031977",
            "assigned_role": "Backend & Core Engines Lead",
            "objective": "O3, O4",
            "key_contribution": (
                "Engineered O3 ghost-service detector (pods, QPS, commit-age), O4 circuit-broken "
                "directory client, successor ranker, and FastAPI/SQLite core."
            ),
            "ai_tool": "Generative AI Assistant (Pending confirmation)",
            "ai_context": "Language editing, syntax reference, boilerplate",
            "ai_section": "Chapters 4, 5 (5.3–5.4), 6 (6.5–6.6)",
            "ai_check": (
                "Verified logic against HTTPX timeout/breaker unit tests and live API runs "
                "(pending member sign-off)."
            ),
        },
        {
            "name": "Kurma Krishna Kishore",
            "id": "2300032412",
            "assigned_role": "Data Ingestion & Persistence Lead",
            "objective": "O2",
            "key_contribution": (
                "Built regex-based O2 reference derivation pipeline, Git contributor aggregation, "
                "and malformed YAML SQLite quarantine persistence."
            ),
            "ai_tool": "Generative AI Assistant (Pending confirmation)",
            "ai_context": "Language editing, syntax reference, boilerplate",
            "ai_section": "Chapters 4 (4.3, 4.6), 5 (5.4)",
            "ai_check": (
                "Verified against Seed 101/999 manifest quarantine checks and SQLite schema audit "
                "(pending member sign-off)."
            ),
        },
        {
            "name": "Ratakonda Varshitha",
            "id": "2300032307",
            "assigned_role": "Benchmark & Verification Lead",
            "objective": "O5",
            "key_contribution": (
                "Configured seeded 180-day testbed (Seed 101/999), negative/acceptance suites, "
                "cluster bootstrap, 250-event fault campaign, and socket load benchmarks."
            ),
            "ai_tool": "Generative AI Assistant (Pending confirmation)",
            "ai_context": "Language editing, syntax reference, boilerplate",
            "ai_section": "Chapters 5 (5.5), 6 (6.2–6.3), 7",
            "ai_check": (
                "Verified plots, statistics, and tables directly against raw JSON/CSV logs and "
                "SHA-256 digests (pending member sign-off)."
            ),
        },
        {
            "name": "Meesala Mohan Surya Prakash",
            "id": "2300032795",
            "assigned_role": "Frontend Portal & Requirements Lead",
            "objective": "O1",
            "key_contribution": (
                "Delivered React 18 TypeScript operator portal, problem-validation model, "
                "ADRs 001–003, risk register, and evaluation rubrics."
            ),
            "ai_tool": "Generative AI Assistant (Pending confirmation)",
            "ai_context": "Language editing, syntax reference, boilerplate",
            "ai_section": "Chapters 1, 3, 5 (5.2), 9",
            "ai_check": (
                "Verified portal UI in live Chrome captures and traced requirements against codebase "
                "(pending member sign-off)."
            ),
        },
    ]
    for mem in members:
        mem["role"] = f"[{mem['assigned_role']} | {mem['objective']}] {mem['key_contribution']}"

    guide_name = "Dr. Kasula Venkata Durga Kiran"
    guide_desig = "Professor"
    guide_emp = "Employee ID: 1379"
    department = "Department of Computer Science and Engineering"
    guide_full = f"{guide_name}, {guide_desig}, Department of CSE, {guide_emp}"

    if is_ind:
        return {
            "is_individual": True,
            "members": [
                {
                    **mem,
                    "name": f"Member {idx}",
                    "id": "__________",
                }
                for idx, mem in enumerate(members, start=1)
            ],
            "cover_members": ["__________  |  __________"],
            "guide_name": guide_name,
            "guide_desig": guide_desig,
            "guide_emp": guide_emp,
            "guide": guide_full,
            "department": department,
            "team_no": "C2C-163",
            "specialization": "__________",
            "lead_label": "Member 1",
        }
    return {
        "is_individual": False,
        "members": members,
        "cover_members": [f"{m['name']}  |  {m['id']}" for m in members],
        "guide_name": guide_name,
        "guide_desig": guide_desig,
        "guide_emp": guide_emp,
        "guide": guide_full,
        "department": department,
        "team_no": "C2C-163",
        "specialization": "__________",
        "lead_label": "Kouluri Mithin",
    }


ABBREVIATIONS = [
    ("AC", "Acceptance Condition (AC-1 through AC-4)"),
    ("ADR", "Architecture Decision Record (ADR-001 through ADR-003)"),
    ("API", "Application Programming Interface"),
    ("ATD", "Architectural Technical Debt"),
    ("CI", "Confidence Interval / Continuous Integration"),
    ("CNCF", "Cloud Native Computing Foundation"),
    ("CORS", "Cross-Origin Resource Sharing"),
    ("DFD", "Data Flow Diagram"),
    ("DTO", "Data Transfer Object"),
    ("E2E", "End-to-End"),
    ("ENOSPC", "Error No Space Left on Device"),
    ("ER", "Entity-Relationship"),
    ("FNR / FPR", "False Negative Rate / False Positive Rate"),
    ("FR", "Functional Requirement (FR-1 through FR-7)"),
    ("HTTP", "Hypertext Transfer Protocol"),
    ("IDP", "Internal Developer Portal"),
    ("JSON", "JavaScript Object Notation"),
    ("K8s", "Kubernetes"),
    ("KPI", "Key Performance Indicator (KPI-1 through KPI-6)"),
    ("LDAP", "Lightweight Directory Access Protocol"),
    ("ML", "Machine Learning"),
    ("MTTR", "Mean Time to Resolution / Recovery"),
    ("NFR", "Non-Functional Requirement (NFR-1 through NFR-6)"),
    ("NT", "Negative Test (NT-1 through NT-5, NT-X1, NT-X2)"),
    ("O1–O5", "Project Objectives 1 through 5"),
    ("ORM", "Object-Relational Mapping"),
    ("pp", "Percentage Points"),
    ("QPS", "Queries / Requests Per Second"),
    ("RBAC", "Role-Based Access Control"),
    ("REST", "Representational State Transfer"),
    ("SDG", "Sustainable Development Goal"),
    ("SHA-256", "Secure Hash Algorithm with 256-bit digest"),
    ("SLO / SLI", "Service Level Objective / Service Level Indicator"),
    ("SPA", "Single Page Application"),
    ("TTL", "Time-To-Live"),
    ("YAML", "YAML Ain't Markup Language"),
]


REFERENCES = [
    '[1] Spotify AB and Cloud Native Computing Foundation (CNCF), "Backstage Software Catalog: Descriptor Format, Life of an Entity, and External Integrations," Official Documentation, 2024–2026. [Online]. Available: https://backstage.io/docs/features/software-catalog/',
    '[2] S. S. de Toledo, A. Martini, A. Przybyszewska, and D. I. K. Sjøberg, "Architectural Technical Debt in Microservices: A Case Study in a Large Company," in Proc. 2nd Int. Conf. on Technical Debt (TechDebt \'19), Montreal, QC, Canada, May 2019, pp. 78–87, doi: 10.1109/TechDebt.2019.00026.',
    '[3] S. S. de Toledo, A. Martini, and D. I. K. Sjøberg, "Identifying architectural technical debt, principal, and interest in microservices: A multiple-case study," Journal of Systems and Software, vol. 177, Art. 110968, Jul. 2021, doi: 10.1016/j.jss.2021.110968.',
    '[4] D. Taibi and V. Lenarduzzi, "On the Definition of Microservice Bad Smells," IEEE Software, vol. 35, no. 3, pp. 56–62, May/Jun. 2018, doi: 10.1109/MS.2018.2141031.',
    '[5] J. Soldani, D. A. Tamburri, and W.-J. van den Heuvel, "The pains and gains of microservices: A systematic grey literature review," Journal of Systems and Software, vol. 146, pp. 215–232, Dec. 2018, doi: 10.1016/j.jss.2018.09.082.',
    '[6] C. Bird, N. Nagappan, B. Murphy, H. Gall, and P. Devanbu, "Don\'t Touch My Code! Examining the Effects of Ownership on Software Quality," in Proc. 19th ACM SIGSOFT Symp. and 13th European Conf. on Foundations of Software Engineering (ESEC/FSE), Szeged, Hungary, Sep. 2011, pp. 4–14, doi: 10.1145/2025113.2025119.',
    '[7] G. Avelino, L. Passos, A. Hora, and M. T. Valente, "A Novel Approach for Estimating Truck Factors," in Proc. 24th IEEE Int. Conf. on Program Comprehension (ICPC), Austin, TX, USA, May 2016, pp. 1–10, doi: 10.1109/ICPC.2016.7503718.',
    '[8] M. T. Nygard, Release It! Design and Deploy Production-Ready Software. Raleigh, NC, USA: Pragmatic Bookshelf, 2007.',
    '[9] N. C. Mendonça, C. M. Aderaldo, J. Cámara, and D. Garlan, "Model-Based Analysis of Microservice Resiliency Patterns," in Proc. IEEE Int. Conf. on Software Architecture (ICSA), Salvador, Brazil, Mar. 2020, pp. 114–124, doi: 10.1109/ICSA47634.2020.00019.',
    '[10] Kubernetes Authors, "Configure Liveness, Readiness and Startup Probes," Kubernetes Official Documentation, 2026. [Online]. Available: https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/',
    '[11] J. Cohen, "A Coefficient of Agreement for Nominal Scales," Educational and Psychological Measurement, vol. 20, no. 1, pp. 37–46, Apr. 1960, doi: 10.1177/001316446002000104.',
    '[12] A. C. Cameron, J. B. Gelbach, and D. L. Miller, "Bootstrap-Based Improvements for Inference with Clustered Errors," The Review of Economics and Statistics, vol. 90, no. 3, pp. 414–427, Aug. 2008, doi: 10.1162/rest.90.3.414.',
]
