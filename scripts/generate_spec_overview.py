"""Specification overview and dependency diagram generator.

Scans all specification documents under docs/product/specs/ and produces:
- docs/product/specs/README.md (Multi-domain root index and high-level Mermaid graph)
- docs/product/specs/<domain>/README.md (Domain-specific indices and diagrams)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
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

        # Count features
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


def build_mermaid_graph(*, specs: list[SpecItem]) -> str:
    """Build a Mermaid flowchart illustrating relationships between specifications."""
    if not specs:
        return "```mermaid\ngraph TD\n    EMPTY[No specifications found]\n```"

    lines = ["```mermaid", "graph TD"]

    # Subgraph per domain
    by_domain: dict[str, list[SpecItem]] = {}
    for spec in specs:
        by_domain.setdefault(spec.domain, []).append(spec)

    all_ids = {spec.doc_id for spec in specs}

    for domain, domain_specs in sorted(by_domain.items()):
        domain_label = DOMAIN_TITLES.get(domain, domain.upper())
        lines.append(f'    subgraph {domain.upper()}["{domain_label}"]')
        for spec in domain_specs:
            safe_title = spec.title.replace('"', "'")
            lines.append(f'        {spec.context_id}["<b>{spec.context_id}</b><br>{safe_title}"]')
        lines.append("    end")

    # Edges
    edges_added = False
    for spec in specs:
        for rel in spec.related_specs:
            target_context = rel.removeprefix("SPEC-")
            if rel in all_ids:
                lines.append(f"    {spec.context_id} --> {target_context}")
                edges_added = True

    if not edges_added:
        lines.append("    %% No inter-specification links declared")

    lines.append("```")
    return "\n".join(lines)


def generate_root_readme(*, specs: list[SpecItem]) -> str:
    """Generate the root docs/product/specs/README.md markdown document."""
    mermaid = build_mermaid_graph(specs=specs)

    lines = [
        "---",
        "id: SPEC-OVERVIEW-ROOT",
        "title: Specification Overview and Architecture Map",
        "type: architecture",
        "status: active",
        "description: Master index and dependency visualization for context-bounded specifications across all domains.",
        "tags: [specification, overview, architecture, index]",
        "---",
        "",
        "# Specification Catalog & Dependency Map",
        "",
        "> High-level index of context-bounded specifications across Scene Designer (`dsn/`), Framework (`fw/`), "
        "and Game (`game/`) domains. Automatically generated by `scripts/generate_spec_overview.py`.",
        "",
        "## Domain Subdirectories",
        "- [Scene Designer (`dsn/`)](./dsn/README.md) — Visual tooling and scene authoring.",
        "- [Engine Framework (`fw/`)](./fw/README.md) — Core game loop, runtime, audio, and pathfinding.",
        "- [Demo Game (`game/`)](./game/README.md) — Reference game narrative, scenes, and puzzles.",
        "",
        "## Dependency & Context Relationship Graph",
        "",
        mermaid,
        "",
        "## Master Specification Index",
        "",
        "| Domain | Context ID | Specification Title | Status | Features | Path |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for spec in sorted(specs, key=lambda s: (s.domain, s.context_id)):
        rel_path = f"./{spec.domain}/{spec.context_id}.md"
        lines.append(
            f"| `{spec.domain}` | `[{spec.context_id}]({rel_path})` | {spec.title} | `{spec.status}` "
            f"| {spec.feature_count} | [{spec.file_path.name}]({rel_path}) |"
        )

    lines.append("")
    return "\n".join(lines)


def generate_domain_readme(*, domain: str, specs: list[SpecItem]) -> str:
    """Generate a domain-specific docs/product/specs/<domain>/README.md document."""
    domain_specs = [s for s in specs if s.domain == domain]
    domain_title = DOMAIN_TITLES.get(domain, domain.upper())
    mermaid = build_mermaid_graph(specs=domain_specs)

    lines = [
        "---",
        f"id: SPEC-OVERVIEW-{domain.upper()}",
        f'title: "{domain_title} Specifications"',
        "type: architecture",
        "status: active",
        f"description: Specification catalog and context boundary diagram for {domain_title}.",
        f"tags: [specification, {domain}, overview]",
        "---",
        "",
        f"# {domain_title}",
        "",
        f"> Context-bounded specification documents for {domain_title}. "
        "Automatically generated by `scripts/generate_spec_overview.py`.",
        "",
        "## Context Dependency Graph",
        "",
        mermaid,
        "",
        "## Specifications",
        "",
        "| Context ID | Title | Status | Features | Description |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]

    if not domain_specs:
        lines.append("| — | *(No specifications defined yet)* | — | — | — |")
    else:
        for spec in sorted(domain_specs, key=lambda s: s.context_id):
            rel_path = f"./{spec.context_id}.md"
            lines.append(
                f"| `[{spec.context_id}]({rel_path})` | {spec.title} | `{spec.status}` | {spec.feature_count} | "
                f"{spec.description} |"
            )

    lines.append("")
    return "\n".join(lines)


def update_all_spec_overviews(*, specs_dir: Path = SPECS_ROOT) -> dict[Path, str]:
    """Generate and write all README.md overview files. Returns mapping of path to content."""
    specs = collect_specs(specs_dir=specs_dir)
    results: dict[Path, str] = {}

    # Root README
    root_readme_path = specs_dir / "README.md"
    root_content = generate_root_readme(specs=specs)
    root_readme_path.write_text(root_content, encoding="utf-8")
    results[root_readme_path] = root_content

    # Domain READMEs
    for domain in ALLOWED_DOMAINS:
        domain_dir = specs_dir / domain
        domain_dir.mkdir(parents=True, exist_ok=True)
        domain_readme_path = domain_dir / "README.md"
        domain_content = generate_domain_readme(domain=domain, specs=specs)
        domain_readme_path.write_text(domain_content, encoding="utf-8")
        results[domain_readme_path] = domain_content

    return results


def main() -> None:
    """CLI entrypoint."""
    results = update_all_spec_overviews()
    for path in results:
        rel = path.relative_to(REPO_ROOT)
        print(f"Generated overview: {rel}")


if __name__ == "__main__":
    main()
