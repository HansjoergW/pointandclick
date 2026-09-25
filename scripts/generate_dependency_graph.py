"""Generate a Mermaid.js module dependency graph using Python's standard ast library."""

from __future__ import annotations

import ast
from pathlib import Path


def generate_mermaid_graph(
    *,
    source_root: Path = Path("src/pacframework"),
    package_prefix: str = "pacframework.",
    include_init: bool = False,
    group_by_subpackage: bool = True,
) -> str:
    """Analyze Python files in source_root and build a Mermaid flowchart.

    Args:
        source_root: Path to the root directory containing source code.
        package_prefix: Prefix to identify internal project imports.
        include_init: Whether to include __init__.py files in the graph.
        group_by_subpackage: Whether to cluster modules into Mermaid subgraphs by top package.

    Returns:
        A formatted Mermaid flowchart string.
    """
    edges: set[tuple[str, str]] = set()
    modules: set[str] = set()

    # Find all python files
    py_files = sorted(source_root.rglob("*.py"))

    for py_file in py_files:
        if not include_init and py_file.name == "__init__.py":
            continue

        rel_path = py_file.relative_to(source_root.parent)
        mod_name = rel_path.with_suffix("").as_posix().replace("/", ".")
        modules.add(mod_name)

        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except Exception:
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                target = node.module
                if target.startswith(package_prefix):
                    # Check if target is a module or submodule
                    edges.add((mod_name, target))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith(package_prefix):
                        edges.add((mod_name, alias.name))

    lines: list[str] = ["```mermaid", "graph TD"]

    # Normalize identifiers for Mermaid syntax
    def node_id(name: str) -> str:
        return name.replace(".", "_")

    # Optional: group by subpackage (e.g. core, presentation, builder, cli)
    if group_by_subpackage:
        groups: dict[str, list[str]] = {}
        for mod in sorted(modules):
            parts = mod.split(".")
            group_name = parts[1] if len(parts) > 1 else "root"
            groups.setdefault(group_name, []).append(mod)

        for group, group_mods in sorted(groups.items()):
            lines.append(f"    subgraph {group.upper()} [{group}]")
            for mod in group_mods:
                short_label = mod.replace("pacframework.", "")
                lines.append(f'        {node_id(mod)}["{short_label}"]')
            lines.append("    end")

    # Add edges
    for src, dst in sorted(edges):
        # We only draw edges to known internal modules (or their base packages)
        lines.append(f"    {node_id(src)} --> {node_id(dst)}")

    lines.append("```")
    return "\n".join(lines)


if __name__ == "__main__":
    out_dir = Path("docs/product/architecture")
    out_file = out_dir / "module_dependencies_graph.md"

    graph_content = generate_mermaid_graph()

    frontmatter = """---
id: ARC-MODULE-DEPENDENCIES-GRAPH
title: Module Dependencies Graph
type: architecture
status: draft
description: Complete automatically generated module dependency graph across pacframework source code.
tags: [architecture, module, dependencies, graph, mermaid]
---

# Module Dependency Graph (pacframework)

"""
    full_doc = f"{frontmatter}{graph_content}\n"

    out_file.write_text(full_doc, encoding="utf-8")
    print(f"Generated dependency graph at: {out_file}")

