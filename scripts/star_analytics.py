"""Offline analytics, link extractor, and duplicate detector for starred repository indexes."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Sequence

_GH_REPO_RE = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)")


@dataclass(frozen=True)
class CategorySummary:
    """Link and repository counts for a single curated markdown catalog file."""

    filename: str
    unique_repos: int
    total_links: int
    top_owners: List[str]

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class CatalogHealthReport:
    """Aggregate health report across markdown catalogs in my-starred-repos."""

    files_scanned: int
    total_github_links: int
    unique_github_repos: int
    duplicate_repo_mentions: int
    categories: List[CategorySummary]
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["categories"] = [c.to_dict() for c in self.categories]
        return data


def extract_github_repos(markdown_text: str) -> List[str]:
    """Extract normalized 'owner/repo' slugs from GitHub URLs in markdown text."""
    repos: List[str] = []
    for raw in _GH_REPO_RE.findall(markdown_text):
        cleaned = raw.rstrip(").,]\"'").removesuffix(".git")
        if "/" in cleaned and not cleaned.endswith("/"):
            repos.append(cleaned)
    return repos


def analyze_catalog_files(paths: Sequence[Path]) -> CatalogHealthReport:
    """Audit a sequence of markdown files for unique repos, top owners, and duplicates."""
    all_mentions: List[str] = []
    summaries: List[CategorySummary] = []

    for path in sorted(paths):
        text = path.read_text(encoding="utf-8", errors="ignore")
        mentions = extract_github_repos(text)
        all_mentions.extend(mentions)
        unique = set(m.lower() for m in mentions)
        owner_counts: Dict[str, int] = {}
        for slug in unique:
            owner = slug.split("/", 1)[0]
            owner_counts[owner] = owner_counts.get(owner, 0) + 1
        top_owners = [
            owner
            for owner, _ in sorted(owner_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
        ]
        summaries.append(
            CategorySummary(
                filename=path.name,
                unique_repos=len(unique),
                total_links=len(mentions),
                top_owners=top_owners,
            )
        )

    global_unique = set(m.lower() for m in all_mentions)
    duplicates = max(0, len(all_mentions) - len(global_unique))
    sig = json.dumps(
        {
            "files": len(summaries),
            "unique": len(global_unique),
            "total": len(all_mentions),
        },
        sort_keys=True,
    )
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return CatalogHealthReport(
        files_scanned=len(summaries),
        total_github_links=len(all_mentions),
        unique_github_repos=len(global_unique),
        duplicate_repo_mentions=duplicates,
        categories=summaries,
        digest_sha256=digest,
    )


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    targets = [
        p
        for p in sorted(root.glob("*.md"))
        if p.name not in {"README_ORIGINAL_BACKUP.md"}
    ]
    report = analyze_catalog_files(targets)
    print(json.dumps(report.to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
