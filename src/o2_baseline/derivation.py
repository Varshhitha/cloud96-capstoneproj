"""
O2 Baseline — Real Catalogue Entry Derivation Engine.
Derives service catalogue entries directly from raw, uncurated sources:
  1. Kubernetes Deployment YAML manifests (extracts name, tier, team, ports, image, replica spec)
  2. Git commit history logs (.gitlog format) (extracts authors, commit share, first/last commit dates)
  3. Correlates authors with primary owner attribution based on commit share.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class DerivedCatalogueEntry:
    service_id: str
    name: str
    tier: str
    team: str
    primary_owner_email: str
    contributor_emails: list[str] = field(default_factory=list)
    repo_url: str = ""
    container_image: str = ""
    container_port: int = 0
    replicas: int = 0
    first_commit_date: str = ""
    last_commit_date: str = ""
    total_commits: int = 0
    environment_vars: dict[str, str] = field(default_factory=dict)
    derived_from_manifest: str = ""
    derived_from_gitlog: str = ""


class CatalogueDerivationEngine:
    """Derives structured catalogue entries from raw YAMLs and git logs."""

    def __init__(self, manifests_dir: Path | str, gitlogs_dir: Path | str):
        self.manifests_dir = Path(manifests_dir)
        self.gitlogs_dir = Path(gitlogs_dir)

    def derive_all(self) -> dict[str, DerivedCatalogueEntry]:
        catalogue: dict[str, DerivedCatalogueEntry] = {}
        manifest_files = list(self.manifests_dir.glob("*-deployment.yaml"))

        for m_file in manifest_files:
            entry = self._parse_manifest(m_file)
            if entry:
                # Correlate with corresponding git log
                gitlog_file = self.gitlogs_dir / f"{entry.service_id}.gitlog"
                if gitlog_file.exists():
                    self._enrich_from_gitlog(entry, gitlog_file)
                catalogue[entry.service_id] = entry

        return catalogue

    def _parse_manifest(self, path: Path) -> DerivedCatalogueEntry | None:
        content = path.read_text(encoding="utf-8")
        
        # Simple robust regex-based extraction from raw K8s YAML (zero external yaml dependency required)
        name_match = re.search(r"name:\s*([a-zA-Z0-9_\-]+)", content)
        if not name_match:
            return None
        service_id = name_match.group(1).strip()
        
        tier_match = re.search(r"app\.kubernetes\.io/tier:\s*([^\s\n]+)", content)
        tier = tier_match.group(1).strip() if tier_match else "TIER-3"

        team_match = re.search(r"app\.kubernetes\.io/team:\s*([^\s\n]+)", content)
        team = team_match.group(1).strip() if team_match else "Unknown"

        owner_match = re.search(r"owner\.email:\s*\"?([^\s\"\n]+)\"?", content)
        manifest_owner = owner_match.group(1).strip() if owner_match else ""

        repo_match = re.search(r"repo\.vcs\.url:\s*\"?([^\s\"\n]+)\"?", content)
        repo_url = repo_match.group(1).strip() if repo_match else ""

        image_match = re.search(r"image:\s*([^\s\n]+)", content)
        container_image = image_match.group(1).strip() if image_match else ""

        port_match = re.search(r"containerPort:\s*(\d+)", content)
        port = int(port_match.group(1)) if port_match else 80

        replica_match = re.search(r"replicas:\s*(\d+)", content)
        replicas = int(replica_match.group(1)) if replica_match else 1

        # Extract environment variables
        env_vars = {}
        env_matches = re.findall(r"-\s*name:\s*([A-Z0-9_]+)\s*\n\s*value:\s*\"?([^\n\"]+)\"?", content)
        for k, v in env_matches:
            env_vars[k.strip()] = v.strip()

        # Human-readable title
        human_name = service_id.replace("svc-", "").replace("-", " ").title() + " Service"

        return DerivedCatalogueEntry(
            service_id=service_id,
            name=human_name,
            tier=tier,
            team=team,
            primary_owner_email=manifest_owner,
            repo_url=repo_url,
            container_image=container_image,
            container_port=port,
            replicas=replicas,
            environment_vars=env_vars,
            derived_from_manifest=path.name,
        )

    def _enrich_from_gitlog(self, entry: DerivedCatalogueEntry, gitlog_path: Path):
        content = gitlog_path.read_text(encoding="utf-8")
        entry.derived_from_gitlog = gitlog_path.name

        # Parse commits, authors, and dates
        author_counts: dict[str, int] = {}
        commit_dates: list[str] = []

        # Match commit blocks
        # Author: <email>
        # Date:   <iso_date>
        author_matches = re.findall(r"Author:\s*([^\s\n]+)", content)
        for a in author_matches:
            author_counts[a] = author_counts.get(a, 0) + 1

        date_matches = re.findall(r"Date:\s*([^\n]+)", content)
        for d in date_matches:
            commit_dates.append(d.strip())

        entry.total_commits = sum(author_counts.values())

        if commit_dates:
            entry.first_commit_date = commit_dates[0]
            entry.last_commit_date = commit_dates[-1]

        if author_counts:
            # Sort authors by commit volume
            sorted_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)
            dominant_author = sorted_authors[0][0]
            
            # If manifest owner is empty or divergent, primary author is derived from dominant commit share
            if not entry.primary_owner_email or entry.primary_owner_email not in author_counts:
                entry.primary_owner_email = dominant_author

            entry.contributor_emails = [a for a, _ in sorted_authors if a != entry.primary_owner_email]
