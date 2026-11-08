"""Parser and metadata structures for specification documents."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SPECS_ROOT = REPO_ROOT / "docs" / "product" / "specs"
ALLOWED_DOMAINS = ("dsn", "fw", "game")

DOMAIN_TITLES = {
    "dsn": "Scene Designer & Visual Tooling (`dsn`)",
    "fw": "Framework & Engine Runtime (`fw`)",
    "game": "Demo Game Story & Gameplay (`game`)",
}

FEATURE_HEADER_PATTERN = re.compile(r"^###\s+F-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}:\s*(.+)$")


@dataclass(frozen=True)
class SpecItem:
    """Parsed metadata representation of a single specification document."""

    context_id: str
    doc_id: str
    title: str
    status: str
    domain: str
    description: str
    file_path: Path
    related_specs: list[str] = field(default_factory=list)
    feature_count: int = 0


def parse_frontmatter(*, content: str) -> tuple[dict[str, Any], str]:
    """Extract YAML frontmatter and body from a markdown document."""
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content
    try:
        data = yaml.safe_load(parts[1]) or {}
        return data, parts[2]
    except Exception:
        return {}, parts[2]


def collect_specs(*, specs_dir: Path = SPECS_ROOT) -> list[SpecItem]:
    """Scan all markdown files in domain directories and parse their metadata."""
    if not specs_dir.is_dir():
        return []

    specs: list[SpecItem] = []
    for md_file in sorted(specs_dir.glob("*/*.md")):
        if md_file.name == ".gitkeep" or md_file.name.lower() == "readme.md":
            continue

        domain = md_file.parent.name
        if domain not in ALLOWED_DOMAINS:
            continue

        content = md_file.read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(content=content)
        context_id = frontmatter.get("context_id") or md_file.stem
        doc_id = frontmatter.get("id") or f"SPEC-{context_id}"
        title = frontmatter.get("title") or context_id
        status = frontmatter.get("status") or "DRAFT"
        description = frontmatter.get("description") or ""
        related = frontmatter.get("related_specs") or []
        if isinstance(related, str):
            related = [related]

        feature_count = sum(1 for line in body.splitlines() if FEATURE_HEADER_PATTERN.match(line.strip()))

        specs.append(
            SpecItem(
                context_id=context_id,
                doc_id=doc_id,
                title=title,
                status=status,
                domain=domain,
                description=description,
                file_path=md_file,
                related_specs=list(related),
                feature_count=feature_count,
            )
        )

    return specs

