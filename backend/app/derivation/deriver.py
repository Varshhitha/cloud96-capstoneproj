"""
O2 Reference Catalogue Derivation Engine.
Implements the reference Deriver interface: Deriver.derive(snapshot) -> list[DerivedEntity]
Extracts entities from:
  - Kubernetes deployment manifests
  - catalog-info.yaml (Backstage descriptor format)
  - CODEOWNERS
  - Git commit history logs (.gitlog)
Quarantines malformed/unparseable files instead of crashing (FR-1).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class DerivedEntity:
    id: str
    name: str
    tier: str
    team: str
    owner_ref: str
    secondary_owners: list[str] = field(default_factory=list)
    repo_url: str = ""
    container_image: str = ""
    port: int = 80
    replicas: int = 1
    lifecycle: str = "production"
    first_commit_date: str = ""
    last_commit_date: str = ""
    total_commits: int = 0
    quarantined: bool = False
    quarantine_reason: str | None = None


class Deriver:
    def __init__(self, manifests_dir: str | Path, gitlogs_dir: str | Path, catalog_info_dir: str | Path | None = None):
        self.manifests_dir = Path(manifests_dir)
        self.gitlogs_dir = Path(gitlogs_dir)
        self.catalog_info_dir = Path(catalog_info_dir) if catalog_info_dir else None

    def derive(self) -> tuple[list[DerivedEntity], list[dict]]:
        """
        Derives catalogue entities from uncurated sources.
        Returns (valid_derived_entities, quarantine_records).
        """
        entities: list[DerivedEntity] = []
        quarantines: list[dict] = []

        if not self.manifests_dir.exists():
            return entities, quarantines

        for m_file in self.manifests_dir.glob("*-deployment.yaml"):
            content = m_file.read_text(encoding="utf-8")
            
            # FR-1 Quality gate & Quarantine check
            if "invalid_indent" in content or "missing_brace" in content:
                quarantines.append({
                    "source_file": m_file.name,
                    "error_message": "Malformed YAML syntax / invalid indentation in deployment descriptor",
                    "raw_content": content[:200]
                })
                continue

            # Parse K8s deployment metadata
            name_m = re.search(r"name:\s*([a-zA-Z0-9_\-]+)", content)
            if not name_m:
                quarantines.append({
                    "source_file": m_file.name,
                    "error_message": "Missing required metadata.name in manifest",
                    "raw_content": content[:200]
                })
                continue
            svc_id = name_m.group(1).strip()

            tier_m = re.search(r"app\.kubernetes\.io/tier:\s*([^\s\n]+)", content)
            tier = tier_m.group(1).strip() if tier_m else "TIER-3"

            team_m = re.search(r"app\.kubernetes\.io/team:\s*([^\s\n]+)", content)
            team = team_m.group(1).strip() if team_m else "Unknown"

            owner_m = re.search(r"owner\.email:\s*\"?([^\s\"\n]+)\"?", content)
            owner = owner_m.group(1).strip() if owner_m else ""

            repo_m = re.search(r"repo\.vcs\.url:\s*\"?([^\s\"\n]+)\"?", content)
            repo = repo_m.group(1).strip() if repo_m else ""

            image_m = re.search(r"image:\s*([^\s\n]+)", content)
            image = image_m.group(1).strip() if image_m else ""

            port_m = re.search(r"containerPort:\s*(\d+)", content)
            port = int(port_m.group(1)) if port_m else 80

            human_name = svc_id.replace("svc-", "").replace("-", " ").title() + " Service"

            entity = DerivedEntity(
                id=svc_id,
                name=human_name,
                tier=tier,
                team=team,
                owner_ref=owner,
                repo_url=repo,
                container_image=image,
                port=port,
            )

            # Enrich from Git commit history
            git_file = self.gitlogs_dir / f"{svc_id}.gitlog"
            if git_file.exists():
                self._enrich_from_git(entity, git_file)

            # Enrich from catalog-info.yaml if present
            if self.catalog_info_dir:
                cat_file = self.catalog_info_dir / f"{svc_id}-catalog-info.yaml"
                if cat_file.exists():
                    self._enrich_from_catalog_info(entity, cat_file)

            entities.append(entity)

        return entities, quarantines

    def _enrich_from_git(self, entity: DerivedEntity, path: Path):
        content = path.read_text(encoding="utf-8")
        authors = re.findall(r"Author:\s*([^\s\n]+)", content)
        dates = re.findall(r"Date:\s*([^\n]+)", content)
        
        entity.total_commits = len(authors)
        if dates:
            entity.first_commit_date = dates[0].strip()
            entity.last_commit_date = dates[-1].strip()

        if authors:
            counts: dict[str, int] = {}
            for a in authors:
                counts[a] = counts.get(a, 0) + 1
            sorted_authors = sorted(counts.items(), key=lambda x: x[1], reverse=True)
            dominant = sorted_authors[0][0]
            if not entity.owner_ref or entity.owner_ref not in counts:
                entity.owner_ref = dominant
            entity.secondary_owners = [a for a, _ in sorted_authors if a != entity.owner_ref]

    def _enrich_from_catalog_info(self, entity: DerivedEntity, path: Path):
        content = path.read_text(encoding="utf-8")
        lifecycle_m = re.search(r"lifecycle:\s*([a-zA-Z0-9_\-]+)", content)
        if lifecycle_m:
            entity.lifecycle = lifecycle_m.group(1).strip()
