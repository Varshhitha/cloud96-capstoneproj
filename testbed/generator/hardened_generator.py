"""
Advanced Testbed Simulation Generator with Realistic Engineering Noise.
Generates a 180-day operational timeline for ~60 services, 25 people, and 8 teams with:
  - Renamed services and deprecated endpoints
  - Missing and malformed deployment manifests
  - Truncated git history logs
  - Conflicting owners and multi-contributor CODEOWNERS
  - Flapping heartbeats and transient telemetry blackouts
  - Late HR department departures and transfers
  - Weekly ground-truth snapshots across 180 days (for AC-1)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path


FIRST_NAMES = [
    "Alex", "Blake", "Casey", "Dana", "Evan", "Finley", "Glenn", "Harper",
    "Indie", "Jordan", "Kai", "Logan", "Morgan", "Nico", "Oakley", "Parker",
    "Quinn", "Riley", "Sam", "Taylor", "Val", "Wren", "Avery", "Rowan", "Skyler"
]
LAST_NAMES = [
    "Vance", "Kovacs", "Nakamura", "Patel", "Schneider", "Dubois", "Al-Mansoor",
    "O'Connor", "Lindqvist", "Silva", "Morales", "Gomez", "Kim", "Zhang", "Ivanov",
    "Svensson", "Moreau", "Novak", "Popov", "Rossi", "Schmidt", "Tanaka", "Watanabe", "Yilmaz", "Zimmermann"
]
TEAMS = ["platform", "payments", "core-commerce", "data-eng", "secops", "search-ai", "infra", "observability"]

SERVICE_NOUNS = [
    "auth", "billing", "checkout", "inventory", "shipping", "catalog", "search",
    "recommendation", "notification", "ledger", "reporting", "analytics",
    "ingestion", "etl-pipeline", "gateway", "proxy", "user-profile", "identity",
    "fraud-detection", "pricing", "discount", "tax", "order-router", "fulfillment",
    "webhook-dispatcher", "audit-log", "session-manager", "token-vault", "feed",
    "cms", "media-storage", "transcoder", "subscription", "ratings", "reviews",
    "customer-support", "ticketing", "telemetry-collector", "metrics-aggregator",
    "alertmanager", "secrets-broker", "rate-limiter", "crawler", "document-indexer",
    "export-worker", "import-worker", "email-mailer", "sms-sender", "push-broker",
    "sync-agent", "geo-lookup", "currency-converter", "pdf-generator", "data-scrubber",
    "reconciliation", "cache-warmer", "config-server", "schema-registry", "event-bus", "dead-letter-drain"
]


@dataclass
class ServiceSpec:
    service_id: str
    name: str
    tier: str
    team: str
    primary_owner_email: str
    secondary_owners: list[str]
    repo_url: str
    k8s_image: str
    k8s_port: int
    created_day: int
    last_commit_day: int
    is_ghost: bool
    teardown_day: int | None
    ghost_cause: str | None
    is_renamed: bool = False
    original_id: str | None = None
    has_malformed_yaml: bool = False
    has_truncated_git: bool = False
    has_flapping_telemetry: bool = False


def generate_hardened_dataset(seed: int, out_dir: str):
    rng = random.Random(seed)
    start_date = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    manifests_dir = out_path / "raw_manifests"
    gitlogs_dir = out_path / "raw_git_logs"
    codeowners_dir = out_path / "raw_codeowners"
    catalog_info_dir = out_path / "raw_catalog_info"
    
    for d in [manifests_dir, gitlogs_dir, codeowners_dir, catalog_info_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Generate 25 employees across 8 teams
    employees = []
    for i in range(25):
        fn = FIRST_NAMES[i % len(FIRST_NAMES)]
        ln = LAST_NAMES[i % len(LAST_NAMES)]
        email = f"{fn.lower()}.{ln.lower()}@example.org"
        dept = TEAMS[i % len(TEAMS)]
        
        # Turnover events
        r = rng.random()
        if r < 0.20:
            status = "DEPARTED"
            departure_day = rng.randint(30, 160)
            transfer_day = None
            transferred_to_dept = None
        elif r < 0.35:
            status = "TRANSFERRED"
            departure_day = None
            transfer_day = rng.randint(40, 150)
            transferred_to_dept = rng.choice([t for t in TEAMS if t != dept])
        else:
            status = "ACTIVE"
            departure_day = None
            transfer_day = None
            transferred_to_dept = None

        employees.append({
            "emp_id": f"EMP-{i+1001:04d}",
            "name": f"{fn} {ln}",
            "email": email,
            "department": dept,
            "status": status,
            "departure_day": departure_day,
            "transfer_day": transfer_day,
            "transferred_to_dept": transferred_to_dept,
            "role": "Team Lead" if i < 8 else "Senior Software Engineer"
        })

    # 2. Generate 60 services with realistic noise
    services: list[ServiceSpec] = []
    selected_nouns = rng.sample(SERVICE_NOUNS, 60)

    for idx, noun in enumerate(selected_nouns):
        svc_id = f"svc-{noun}"
        tier = "TIER-1" if idx < 12 else ("TIER-2" if idx < 36 else "TIER-3")
        team = TEAMS[idx % len(TEAMS)]
        team_members = [e for e in employees if e["department"] == team]
        owner = rng.choice(team_members)["email"] if team_members else employees[0]["email"]
        secondaries = [e["email"] for e in team_members if e["email"] != owner][:2]

        created_day = rng.randint(0, 30)
        # Commit staleness distribution
        if rng.random() < 0.35:
            last_commit_day = rng.randint(created_day, 80)  # stale commit history (>90d)
        else:
            last_commit_day = rng.randint(120, 179)

        # Ghost / Decommission dynamics (~25% of portfolio)
        is_ghost = (rng.random() < 0.25)
        if is_ghost:
            teardown_day = rng.randint(50, 140)
            ghost_cause = rng.choice([
                "Container pods decommissioned; YAML forgotten in GitOps repo",
                "Service split into micro-workers; legacy monolith left in K8s",
                "Project canceled after outage; endpoints black-holed",
            ])
        else:
            teardown_day = None
            ghost_cause = None

        # Inject Engineering Noise:
        is_renamed = (rng.random() < 0.10)
        original_id = f"svc-legacy-{noun}" if is_renamed else None
        has_malformed_yaml = (rng.random() < 0.08)  # for NT-3 malformed test
        has_truncated_git = (rng.random() < 0.10)
        has_flapping = (rng.random() < 0.15)

        spec = ServiceSpec(
            service_id=svc_id,
            name=noun.replace("-", " ").title() + " Service",
            tier=tier,
            team=team,
            primary_owner_email=owner,
            secondary_owners=secondaries,
            repo_url=f"git://github.com/org/{svc_id}.git",
            k8s_image=f"registry.internal.org/{svc_id}:v1.{rng.randint(0,9)}.{rng.randint(0,25)}",
            k8s_port=rng.choice([8080, 8000, 9090, 5000, 3000]),
            created_day=created_day,
            last_commit_day=last_commit_day,
            is_ghost=is_ghost,
            teardown_day=teardown_day,
            ghost_cause=ghost_cause,
            is_renamed=is_renamed,
            original_id=original_id,
            has_malformed_yaml=has_malformed_yaml,
            has_truncated_git=has_truncated_git,
            has_flapping_telemetry=has_flapping,
        )
        services.append(spec)

        # Write YAML Manifest (or malformed YAML if noise injected)
        if spec.has_malformed_yaml:
            manifest_content = f"""apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: {svc_id}\n  invalid_indent: [missing_brace\n"""
        else:
            manifest_content = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {svc_id}
  namespace: default
  labels:
    app.kubernetes.io/name: {svc_id}
    app.kubernetes.io/tier: {tier}
    app.kubernetes.io/team: {team}
  annotations:
    owner.email: "{spec.primary_owner_email}"
    repo.vcs.url: "{spec.repo_url}"
spec:
  replicas: 2
  selector:
    matchLabels:
      app: {svc_id}
  template:
    metadata:
      labels:
        app: {svc_id}
    spec:
      containers:
      - name: {noun}
        image: {spec.k8s_image}
        ports:
        - containerPort: {spec.k8s_port}
          name: http
        env:
        - name: SERVICE_ID
          value: "{svc_id}"
        - name: TEAM
          value: "{team}"
"""
        with open(manifests_dir / f"{svc_id}-deployment.yaml", "w", encoding="utf-8") as f:
            f.write(manifest_content)

        # Write catalog-info.yaml (Backstage format)
        catalog_info = f"""apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: {svc_id}
  description: {spec.name}
  annotations:
    backstage.io/managed-by-location: url:{spec.repo_url}/blob/main/catalog-info.yaml
spec:
  type: service
  lifecycle: {"deprecated" if spec.is_ghost else "production"}
  owner: {spec.team}
  system: {spec.team}-domain
"""
        with open(catalog_info_dir / f"{svc_id}-catalog-info.yaml", "w", encoding="utf-8") as f:
            f.write(catalog_info)

        # Write CODEOWNERS
        codeowners_content = f"* @{spec.primary_owner_email} " + " ".join([f"@{s}" for s in spec.secondary_owners]) + "\n"
        with open(codeowners_dir / f"{svc_id}.CODEOWNERS", "w", encoding="utf-8") as f:
            f.write(codeowners_content)

        # Write Git Log
        git_commits = []
        c_date = start_date + timedelta(days=created_day)
        git_commits.append(f"commit {hashlib.sha1(f'{svc_id}-0'.encode()).hexdigest()}\nAuthor: {spec.primary_owner_email}\nDate:   {c_date.isoformat()}\n\n    initial repository setup for {svc_id}\n")
        
        num_commits = 2 if spec.has_truncated_git else rng.randint(5, 25)
        for c_idx in range(1, num_commits):
            comm_day = int(created_day + (c_idx / num_commits) * (last_commit_day - created_day))
            author = spec.primary_owner_email if rng.random() < 0.70 else (rng.choice(spec.secondary_owners) if spec.secondary_owners else spec.primary_owner_email)
            comm_date = start_date + timedelta(days=comm_day, hours=rng.randint(1, 23))
            c_hash = hashlib.sha1(f'{svc_id}-{c_idx}-{comm_day}'.encode()).hexdigest()
            git_commits.append(f"commit {c_hash}\nAuthor: {author}\nDate:   {comm_date.isoformat()}\n\n    feat({noun}): commit #{c_idx}\n")

        with open(gitlogs_dir / f"{svc_id}.gitlog", "w", encoding="utf-8") as f:
            f.write("\n".join(reversed(git_commits)))

    # 3. Generate 180-day telemetry frames (Heartbeats, Ingress QPS, Registry Pods)
    telemetry_timeline = []
    for day in range(180):
        day_str = (start_date + timedelta(days=day)).strftime("%Y-%m-%d")
        day_records = []
        for svc in services:
            is_live = True
            if svc.created_day > day:
                is_live = False
            elif svc.is_ghost and svc.teardown_day is not None and day >= svc.teardown_day:
                is_live = False

            if is_live:
                base_qps = 80.0 if svc.tier == "TIER-1" else (35.0 if svc.tier == "TIER-2" else 8.0)
                # Flapping noise: transient blips
                if svc.has_flapping_telemetry and rng.random() < 0.08:
                    heartbeat = False
                    qps = 0.0
                else:
                    heartbeat = True
                    qps = round(max(0.1, base_qps * (1.0 + rng.uniform(-0.15, 0.15))), 2)
                pods = 2
            else:
                heartbeat = False
                qps = 0.0
                pods = 0

            day_records.append({
                "service_id": svc.service_id,
                "timestamp": day_str,
                "day_index": day,
                "heartbeat_healthy": heartbeat,
                "healthy_pods": pods,
                "requests_per_second": qps,
                "error_rate_5xx": 0.002 if is_live else 0.0,
            })
        telemetry_timeline.append({"date": day_str, "day_index": day, "telemetry": day_records})

    with open(out_path / "telemetry_180d.json", "w", encoding="utf-8") as f:
        json.dump(telemetry_timeline, f)

    # 4. Generate Directory Export
    directory = {
        "export_date": (start_date + timedelta(days=180)).isoformat(),
        "employees": employees
    }
    with open(out_path / "directory_export.json", "w", encoding="utf-8") as f:
        json.dump(directory, f, indent=2)

    # 5. Generate Weekly Ground Truth Snapshots (for AC-1 weekly verification across 180 days)
    weekly_ground_truth = []
    for week in range(26):
        snap_day = week * 7
        snap_date = (start_date + timedelta(days=snap_day)).strftime("%Y-%m-%d")
        
        # Determine employee states on snap_day
        emp_state_map = {}
        for emp in employees:
            if emp["status"] == "DEPARTED" and emp["departure_day"] is not None and snap_day >= emp["departure_day"]:
                emp_state_map[emp["email"]] = "DEPARTED"
            elif emp["status"] == "TRANSFERRED" and emp["transfer_day"] is not None and snap_day >= emp["transfer_day"]:
                emp_state_map[emp["email"]] = "TRANSFERRED"
            else:
                emp_state_map[emp["email"]] = "ACTIVE"

        service_states = []
        for svc in services:
            owner_status = emp_state_map.get(svc.primary_owner_email, "ACTIVE")
            is_stale_ghost = (svc.is_ghost and svc.teardown_day is not None and snap_day >= svc.teardown_day)
            
            # Ground truth classification: ACTIVE | STALE | ORPHANED
            if is_stale_ghost:
                catalogue_state = "STALE"
            elif owner_status == "DEPARTED":
                catalogue_state = "ORPHANED"
            elif snap_day - svc.last_commit_day > 90 and svc.tier != "TIER-1":
                catalogue_state = "STALE"
            else:
                catalogue_state = "ACTIVE"

            service_states.append({
                "service_id": svc.service_id,
                "snap_day": snap_day,
                "owner_email": svc.primary_owner_email,
                "owner_status": owner_status,
                "is_ghost": is_stale_ghost,
                "ground_truth_state": catalogue_state
            })

        weekly_ground_truth.append({
            "week": week,
            "snap_day": snap_day,
            "date": snap_date,
            "services": service_states
        })

    with open(out_path / "weekly_ground_truth_180d.json", "w", encoding="utf-8") as f:
        json.dump(weekly_ground_truth, f, indent=2)

    # 6. Master Oracle
    oracle = {
        "dataset_seed": seed,
        "total_services": len(services),
        "total_employees": len(employees),
        "timeline_days": 180,
        "services": [asdict(s) for s in services],
        "employees": employees,
    }
    with open(out_path / "ground_truth_oracle.json", "w", encoding="utf-8") as f:
        json.dump(oracle, f, indent=2)

    print(f"[{out_dir}] Hardened dataset with noise generated successfully (seed={seed}).")


def main():
    parser = argparse.ArgumentParser(description="CLOUD-96 Hardened Dataset Generator")
    parser.add_argument("--seed-dev", type=int, default=101)
    parser.add_argument("--seed-acc", type=int, default=202)
    args = parser.parse_args()

    generate_hardened_dataset(args.seed_dev, "fixtures/dev")
    generate_hardened_dataset(args.seed_acc, "fixtures/acceptance")


if __name__ == "__main__":
    main()
