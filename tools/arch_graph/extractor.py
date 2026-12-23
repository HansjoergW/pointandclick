"""Extract module nodes and dependency edges from source code via AST."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DependencyGraphData:
    """Extracted module nodes and directional import edges."""

    modules: set[str]
    edges: set[tuple[str, str]]


def _extract_file_imports(
    *,
    py_file: Path,
    mod_name: str,
    package_prefixes: tuple[str, ...],
) -> set[tuple[str, str]]:
    """Parse a single Python file and extract matching internal import edges."""
    try:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    except Exception:
        return set()

    edges: set[tuple[str, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            if any(node.module.startswith(pfx) for pfx in package_prefixes):
                edges.add((mod_name, node.module))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if any(alias.name.startswith(pfx) for pfx in package_prefixes):
                    edges.add((mod_name, alias.name))
    return edges


def _resolve_edges(*, modules: set[str], raw_edges: set[tuple[str, str]]) -> set[tuple[str, str]]:
    """Normalize raw import targets to known module names."""
    resolved_edges: set[tuple[str, str]] = set()
    for src, dst in raw_edges:
        matched_dst = dst if dst in modules else None
        if not matched_dst:
            candidates = [n for n in modules if dst.startswith(n) or n.startswith(dst)]
            if candidates:
                matched_dst = candidates[0]
        if matched_dst and src in modules and src != matched_dst:
            resolved_edges.add((src, matched_dst))
    return resolved_edges


def extract_modules_and_edges(
    *,
    source_roots: tuple[Path, ...] = (Path("src/pacframework"), Path("src/pacdesigner")),
    package_prefixes: tuple[str, ...] = ("pacframework.", "pacdesigner."),
    include_init: bool = False,
) -> DependencyGraphData:
    """Analyze Python files in source_roots and extract internal module names and import edges."""
    modules: set[str] = set()
    raw_edges: set[tuple[str, str]] = set()

    py_files: list[Path] = []
    for s_root in source_roots:
        if s_root.exists():
            py_files.extend(sorted(s_root.rglob("*.py")))

    for py_file in py_files:
        if not include_init and py_file.name == "__init__.py":
            continue

        if "src" in py_file.parts:
            src_idx = py_file.parts.index("src")
            mod_parts = py_file.parts[src_idx + 1 :]
            mod_name = ".".join(mod_parts).replace(".py", "")
        else:
            mod_name = py_file.stem
        modules.add(mod_name)
        raw_edges.update(_extract_file_imports(py_file=py_file, mod_name=mod_name, package_prefixes=package_prefixes))

    resolved_edges = _resolve_edges(modules=modules, raw_edges=raw_edges)
    return DependencyGraphData(modules=modules, edges=resolved_edges)
