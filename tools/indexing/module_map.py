"""Automated Package and Module Map Generator.

Scans `src/pacframework/` and `src/pacdesigner/`, analyzes package summaries,
identifies primary entrypoint symbols, aggregates private submodules, and generates
a concise, human-and-agent-readable Markdown architecture map (`docs/product/architecture/module_map.md`).
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

from tools.indexing.ast_common import get_first_docstring_line

DEFAULT_MODULE_MAP_PATH = Path("docs/product/architecture/module_map.md")

SUBSYSTEM_GROUPS: list[dict[str, str]] = [
    {
        "title": "1. Framework Core Subsystems (`src/pacframework/core/`)",
        "prefix": "src/pacframework/core",
        "description": "Reusable engine state, narrative execution, pathfinding, inventory, and scene logic.",
    },
    {
        "title": "2. Presentation & Rendering (`src/pacframework/presentation/`, `src/pacframework/rendering/`)",
        "prefix": "src/pacframework/presentation",
        "prefix2": "src/pacframework/rendering",
        "description": "Arcade 3.x gameplay views, UI sections, camera coordinators, shaders, and drawables.",
    },
    {
        "title": "3. Builders, CLI & Infrastructure (`src/pacframework/`)",
        "prefix": "src/pacframework/builder",
        "prefix2": "src/pacframework/cli",
        "prefix3": "src/pacframework/testing",
        "description": "Dependency injection builders, command-line interfaces, and test harness mocks.",
    },
    {
        "title": "4. Scene Designer Tooling (`src/pacdesigner/`)",
        "prefix": "src/pacdesigner",
        "description": "Standalone PySide6 visual editor for scenes, walkboxes, and interactive hotspots.",
    },
]


def extract_docstring_summary(*, file_path: Path) -> str:
    """Extract the first non-empty line of a module or package docstring."""
    if not file_path.exists():
        return ""
    try:
        raw_text = file_path.read_text(encoding="utf-8")
        tree = ast.parse(raw_text, filename=str(file_path))
        return get_first_docstring_line(ast.get_docstring(tree))
    except Exception:
        return ""


def _extract_all_symbols(*, stmt: ast.Assign) -> list[str] | None:
    """Extract string symbols if statement is an __all__ assignment."""
    for target in stmt.targets:
        if isinstance(target, ast.Name) and target.id == "__all__" and isinstance(stmt.value, (ast.List, ast.Tuple)):
            return sorted(
                {
                    elt.value
                    for elt in stmt.value.elts
                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str) and not elt.value.startswith("_")
                }
            )
    return None


def extract_key_symbols(*, file_path: Path) -> list[str]:
    """Extract primary public exported classes or functions from a module."""
    if not file_path.exists():
        return []
    try:
        raw_text = file_path.read_text(encoding="utf-8")
        tree = ast.parse(raw_text, filename=str(file_path))
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign):
                all_symbols = _extract_all_symbols(stmt=stmt)
                if all_symbols is not None:
                    return all_symbols
        classes = [stmt.name for stmt in tree.body if isinstance(stmt, ast.ClassDef) and not stmt.name.startswith("_")]
        if classes:
            return sorted(set(classes))
        funcs = [stmt.name for stmt in tree.body if isinstance(stmt, ast.FunctionDef) and not stmt.name.startswith("_")]
        return sorted(set(funcs))
    except Exception:
        return []


def scan_subsystems(*, root_dir: Path | None = None) -> list[dict[str, str]]:
    """Scan and collect package and subsystem metadata under `src/`."""
    root = (root_dir or Path()).resolve()
    src_dir = root / "src"
    subsystems: list[dict[str, str]] = []

    init_files = sorted(src_dir.rglob("__init__.py"))
    for init_file in init_files:
        pkg_dir = init_file.parent
        rel_path = pkg_dir.relative_to(root).as_posix()

        summary = extract_docstring_summary(file_path=init_file)
        symbols = extract_key_symbols(file_path=init_file)

        candidate_modules = [
            p for p in sorted(pkg_dir.glob("*.py")) if p.name != "__init__.py" and not p.name.startswith("_")
        ]

        if not summary or summary.lower().startswith("package subsystem") or "init" in summary.lower():
            for cand in candidate_modules:
                cand_summary = extract_docstring_summary(file_path=cand)
                if cand_summary:
                    summary = cand_summary
                    break

        if not symbols:
            for cand in candidate_modules:
                symbols.extend(extract_key_symbols(file_path=cand))

        sym_str = ", ".join(f"`{s}`" for s in sorted(set(symbols))[:4]) if symbols else "—"
        subsystems.append(
            {
                "path": rel_path,
                "summary": summary or "Package subsystem module.",
                "symbols": sym_str,
            }
        )

    return subsystems


def render_module_map_markdown(*, subsystems: list[dict[str, str]]) -> str:
    """Render the concise Markdown architecture map from scanned subsystems."""
    lines: list[str] = [
        "# Architectural Package & Module Map (Bird's Eye Orientation)",
        "",
        "> [!NOTE]",
        "> This document is automatically generated by `tools/indexing/module_map.py`.",
        "> It provides a birds-eye overview of the repository's subsystems, packages, responsibilities,",
        "> and key entrypoint symbols to navigate the codebase efficiently under the 3-stage orientation funnel.",
        "",
    ]

    for group in SUBSYSTEM_GROUPS:
        lines.append(f"## {group['title']}")
        lines.append("")
        lines.append(group["description"])
        lines.append("")
        lines.append("| Package Directory | Primary Responsibility | Key Entrypoints & Symbols |")
        lines.append("| :--- | :--- | :--- |")

        prefixes = [group["prefix"]]
        if "prefix2" in group:
            prefixes.append(group["prefix2"])
        if "prefix3" in group:
            prefixes.append(group["prefix3"])

        matched = [sub for sub in subsystems if any(sub["path"].startswith(p) for p in prefixes)]

        for item in matched:
            lines.append(f"| `{item['path']}/` | {item['summary']} | {item['symbols']} |")

        lines.append("")

    lines.append("## Testing & Verification Alignment")
    lines.append("")
    lines.append("Engine and tool tests mirror package structures under `tests/`.")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def generate_module_map_content(*, root_dir: Path | None = None) -> str:
    """Generate the markdown content of the module map."""
    subsystems = scan_subsystems(root_dir=root_dir)
    return render_module_map_markdown(subsystems=subsystems)


generate_module_map = generate_module_map_content


def update_module_map_file(
    *,
    map_path: Path | None = None,
    output_path: Path | None = None,
    root_dir: Path | None = None,
) -> bool:
    """Generate and write the module map if changed."""
    root = (root_dir or Path()).resolve()
    target_path = root / (map_path or output_path or DEFAULT_MODULE_MAP_PATH)

    new_content = generate_module_map_content(root_dir=root)

    if target_path.exists():
        existing_content = target_path.read_text(encoding="utf-8")
        if existing_content == new_content:
            return False

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(new_content, encoding="utf-8", newline="\n")
    return True


update_module_map = update_module_map_file


def verify_module_map_sync(
    *,
    map_path: Path | None = None,
    root_dir: Path | None = None,
) -> list[str]:
    """Verify that module_map.md exists and is fully synchronized with disk."""
    root = (root_dir or Path()).resolve()
    target = root / (map_path or DEFAULT_MODULE_MAP_PATH)

    if not target.exists():
        return [f"Module map file '{target.as_posix()}' does not exist."]

    expected = generate_module_map_content(root_dir=root)
    actual = target.read_text(encoding="utf-8")

    if actual != expected:
        return [f"Module map file '{target.as_posix()}' is out-of-date with disk packages."]

    return []


def main() -> None:
    """CLI entrypoint for module map generator."""
    parser = argparse.ArgumentParser(description="Generate and verify architectural module map.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify if module_map.md is up-to-date without modifying it.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_MODULE_MAP_PATH,
        help=f"Target output file path (default: {DEFAULT_MODULE_MAP_PATH})",
    )

    args = parser.parse_args()

    if args.check:
        errors = verify_module_map_sync(map_path=args.output)
        if errors:
            for err in errors:
                print(f"Error: {err}")
            sys.exit(1)
        print(f"Module map is up-to-date: {args.output}")
        sys.exit(0)

    changed = update_module_map_file(output_path=args.output)
    if changed:
        print(f"Updated module map: {args.output}")
    else:
        print(f"Module map already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
