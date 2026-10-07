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
    """Extract the first non-empty line of a module or package docstring.

    Args:
        file_path: Path to the target Python file.

    Returns:
        First non-empty sentence/line of the docstring or an empty string.
    """
    if not file_path.exists():
        return ""
    try:
        raw_text = file_path.read_text(encoding="utf-8")
        tree = ast.parse(raw_text, filename=str(file_path))
        docstring = ast.get_docstring(tree)
        if not docstring:
            return ""
        for line in docstring.splitlines():
            stripped = line.strip()
            if stripped:
                return stripped
    except Exception:
        return ""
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
    """Extract primary public exported classes or functions from a module.

    Args:
        file_path: Path to the Python file.

    Returns:
        Sorted list of primary public symbols.
    """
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
    """Scan and collect package and subsystem metadata under `src/`.

    Args:
        root_dir: Workspace root directory (defaults to current working directory).

    Returns:
        List of dictionaries with package relative paths, summaries, and key symbols.
    """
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

        # If package __init__.py has no docstring or generic comment, inspect candidate modules
        if not summary or summary.lower().startswith("package subsystem") or "init" in summary.lower():
            for cand in candidate_modules:
                cand_summary = extract_docstring_summary(file_path=cand)
                if cand_summary:
                    summary = cand_summary
                    break

        # If package __init__.py has no exports, inspect non-private parent modules in that dir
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


def generate_module_map_content(*, root_dir: Path | None = None) -> str:
    """Generate Markdown content for the concise architecture module map.

    Args:
        root_dir: Workspace root directory.

    Returns:
        Formatted Markdown text guaranteed to stay within compact line bounds.
    """
    subsystems = scan_subsystems(root_dir=root_dir)

    lines: list[str] = [
        "---",
        "id: ARC-MODULE-MAP",
        "title: Architectural Package and Module Map",
        "type: architecture",
        "status: approved",
        "description: Concise high-level orientation map of framework subsystems, designer packages, and primary entrypoints.",
        "tags: [architecture, module-map, orientation, subsystems]",
        "---",
        "",
        "# Architectural Package & Module Map",
        "",
        "> High-level orientation guide mapping subsystems, architectural layers, and primary entrypoint symbols.",
        "> For detailed AST symbol inspection, use `inspect_ast.py symbol <path> <Symbol>` or `find <symbol>`.",
        "",
    ]

    for group in SUBSYSTEM_GROUPS:
        lines.append(f"### {group['title']}")
        lines.append(f"*{group['description']}*")
        lines.append("")
        lines.append("| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |")
        lines.append("| :--- | :--- | :--- |")

        matching = [
            sub
            for sub in subsystems
            if sub["path"].startswith(group["prefix"])
            or (group.get("prefix2") and sub["path"].startswith(group["prefix2"]))
            or (group.get("prefix3") and sub["path"].startswith(group["prefix3"]))
        ]

        for item in matching:
            pkg_name = Path(item["path"]).name
            clean_summary = item["summary"].split(".")[0] + "." if "." in item["summary"] else item["summary"]
            lines.append(f"| [`{pkg_name}`](file:///{item['path']}) | {clean_summary} | {item['symbols']} |")
        lines.append("")

    lines.extend(
        [
            "### 5. Testing & Verification Alignment",
            "- **Unit Tests:** Strictly mirror source files 1:1 (`tests/functional/unit/<pkg>/test_<mod>.py`).",
            "- **Compliance Rules:** Query rules via `inspect_ast.py tests <RULE-ID>`.",
            "- **Fast Pre-Flight:** Validate typing, linting, and formatting via `run_qa.py --preflight`.",
            "",
        ]
    )

    return "\n".join(lines)


def verify_module_map_sync(*, root_dir: Path | None = None, map_path: Path | None = None) -> list[str]:
    """Verify that module_map.md exists and is synchronized with disk.

    Args:
        root_dir: Workspace root directory.
        map_path: Target path to module_map.md.

    Returns:
        List of error strings, empty if synchronized.
    """
    root = (root_dir or Path()).resolve()
    target = (root / (map_path or DEFAULT_MODULE_MAP_PATH)).resolve()

    if not target.exists():
        return [f"Module map file '{target.as_posix()}' does not exist."]

    current_disk_content = target.read_text(encoding="utf-8").replace("\r\n", "\n")
    expected_content = generate_module_map_content(root_dir=root).replace("\r\n", "\n")

    if current_disk_content.strip() != expected_content.strip():
        return ["Module map is out-of-date. Run 'poetry run python scripts/update_module_map.py' to synchronize."]

    return []


def update_module_map_file(*, root_dir: Path | None = None, map_path: Path | None = None) -> bool:
    """Generate and write module_map.md to disk if changed.

    Args:
        root_dir: Workspace root directory.
        map_path: Target output path.

    Returns:
        True if file was created or modified, False otherwise.
    """
    root = (root_dir or Path()).resolve()
    target = (root / (map_path or DEFAULT_MODULE_MAP_PATH)).resolve()

    new_content = generate_module_map_content(root_dir=root)
    if target.exists():
        existing = target.read_text(encoding="utf-8")
        if existing.strip() == new_content.strip():
            return False

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new_content, encoding="utf-8", newline="\n")
    return True


def main() -> None:
    """CLI entry point for update_module_map.py."""
    parser = argparse.ArgumentParser(description="Generate and verify concise package and module map.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify if module_map.md is synchronized with disk without modifying it.",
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
            print("Module map synchronization check FAILED:")
            for err in errors:
                print(f"  - {err}")
            sys.exit(1)
        print("Module map is synchronized with disk.")
        sys.exit(0)

    changed = update_module_map_file(map_path=args.output)
    if changed:
        print(f"Updated module map: {args.output}")
    else:
        print(f"Module map already up-to-date: {args.output}")


if __name__ == "__main__":
    main()
