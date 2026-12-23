"""Generate a Mermaid.js module dependency graph."""

from __future__ import annotations

import argparse
from pathlib import Path

from tools.arch_graph.extractor import extract_modules_and_edges

DEFAULT_OUTPUT_PATH = Path("docs/product/architecture/module_dependencies_graph.md")


def generate_mermaid_graph(
    *,
    source_roots: tuple[Path, ...] = (Path("src/pacframework"), Path("src/pacdesigner")),
    package_prefixes: tuple[str, ...] = ("pacframework.", "pacdesigner."),
    include_init: bool = False,
    group_by_subpackage: bool = True,
) -> str:
    """Analyze Python files in source_roots and build a Mermaid flowchart."""
    data = extract_modules_and_edges(
        source_roots=source_roots,
        package_prefixes=package_prefixes,
        include_init=include_init,
    )

    lines: list[str] = ["```mermaid", "graph TD"]

    def node_id(*, name: str) -> str:
        return name.replace(".", "_")

    if group_by_subpackage:
        groups: dict[str, list[str]] = {}
        for mod in sorted(data.modules):
            parts = mod.split(".")
            if mod.startswith("pacdesigner."):
                group_name = f"designer_{parts[1]}" if len(parts) > 1 else "designer"
            else:
                group_name = parts[1] if len(parts) > 1 else "root"
            groups.setdefault(group_name, []).append(mod)

        for group, group_mods in sorted(groups.items()):
            lines.append(f"    subgraph {group.upper()} [{group}]")
            for mod in group_mods:
                if mod.startswith("pacdesigner."):
                    short_label = f"🎨 {mod.replace('pacdesigner.', '')}"
                else:
                    short_label = mod.replace("pacframework.", "")
                lines.append(f'        {node_id(name=mod)}["{short_label}"]')
            lines.append("    end")

    for src, dst in sorted(data.edges):
        lines.append(f"    {node_id(name=src)} --> {node_id(name=dst)}")

    lines.append("```")
    return "\n".join(lines)


def update_dependency_graph(
    *,
    out_file: Path = DEFAULT_OUTPUT_PATH,
    source_roots: tuple[Path, ...] = (Path("src/pacframework"), Path("src/pacdesigner")),
) -> bool:
    """Generate and write the markdown dependency graph file if content changed."""
    graph_content = generate_mermaid_graph(source_roots=source_roots)

    frontmatter = """---
id: ARC-MODULE-DEPENDENCIES-GRAPH
title: Module Dependencies Graph
type: architecture
status: draft
description: Complete automatically generated module dependency graph across pacframework and pacdesigner source code.
tags: [architecture, module, dependencies, graph, mermaid]
---

# Module Dependency Graph (pacframework & pacdesigner)

"""
    full_doc = f"{frontmatter}{graph_content}\n"

    if out_file.exists():
        existing = out_file.read_text(encoding="utf-8")
        if existing == full_doc:
            return False

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(full_doc, encoding="utf-8", newline="\n")
    return True


def main() -> None:
    """CLI entrypoint for dependency graph generator."""
    parser = argparse.ArgumentParser(description="Generate Mermaid module dependency graph.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Target output file path (default: {DEFAULT_OUTPUT_PATH})",
    )
    args = parser.parse_args()

    changed = update_dependency_graph(out_file=args.output)
    if changed:
        print(f"Generated dependency graph at: {args.output}")
    else:
        print(f"Dependency graph already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
