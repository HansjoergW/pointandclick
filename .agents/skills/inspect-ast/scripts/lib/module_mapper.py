"""Module mapping and package inventory queries for inspect_ast.

Provides:
- inspect_ast map [package]: Parses docs/product/architecture/module_map.md
- inspect_ast modules <package>: Live dynamic AST inspection of all modules in a package
"""

from __future__ import annotations

import ast
from pathlib import Path

DEFAULT_MODULE_MAP_PATH = Path("docs/product/architecture/module_map.md")


def resolve_package_path(*, raw_path: str) -> Path:
    """Resolve a loose, relative, or dotted package name to an existing directory.

    Supports:
    - Direct directories: 'src/pacframework/core', 'src/pacdesigner'
    - Dotted notation: 'pacframework.core.scene', 'pacdesigner.app'
    - Subfolder names: 'canvaspane', 'navigation' (auto-searched under src/ if unique)
    """
    cleaned = raw_path.strip().strip("/\\")

    # 1. Direct path check
    direct = Path(cleaned)
    if direct.is_dir():
        return direct

    # 2. Check under src/
    under_src = Path("src") / cleaned
    if under_src.is_dir():
        return under_src

    # 3. Dotted notation, e.g. pacframework.core.engine
    dotted_parts = cleaned.split(".")
    dotted_path = Path(*dotted_parts)
    if dotted_path.is_dir():
        return dotted_path
    dotted_under_src = Path("src") / dotted_path
    if dotted_under_src.is_dir():
        return dotted_under_src

    # 4. Search for directory name under src/
    candidates: list[Path] = []
    if Path("src").is_dir():
        for d in Path("src").rglob(cleaned):
            if d.is_dir() and not d.name.startswith((".", "_")):
                candidates.append(d)

    if len(candidates) == 1:
        return candidates[0]
    if len(candidates) > 1:
        cand_list = "\n".join(f"- `{c}`" for c in candidates)
        raise ValueError(
            f"Ambiguous package name '{raw_path}'. Multiple candidates found:\n{cand_list}\n"
            f"Please specify the path explicitly, e.g. `src/pacdesigner/{cleaned}`."
        )

    raise FileNotFoundError(f"Package directory not found for: '{raw_path}'")


def get_module_map_markdown(*, package: str | None = None, map_path: Path | None = None) -> str:
    """Read docs/product/architecture/module_map.md and return formatted subsystem overview.

    If package is specified, filters tables to rows matching the package name.
    """
    target_path = map_path or DEFAULT_MODULE_MAP_PATH
    if not target_path.is_file():
        return (
            f"Module map file not found at `{target_path}`.\n"
            "Run `poetry run python -m tools.indexing.module_map` to generate it."
        )

    content = target_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    if not package:
        return content.strip()

    # Filter section by package
    filtered_lines: list[str] = [
        f"### Module Map for Package: `{package}`",
        f"- Source: `{target_path}`",
        "",
        "| Package / Subsystem | Primary Responsibility | Key Entrypoint Symbols |",
        "| :--- | :--- | :--- |",
    ]

    pkg_needle = package.lower().strip()
    match_count = 0

    for line in lines:
        if line.startswith("| [`") and pkg_needle in line.lower():
            filtered_lines.append(line)
            match_count += 1

    if match_count == 0:
        return (
            f"No package matching `{package}` found in `{target_path}`.\n"
            f"Try running `inspect_ast.py map` without arguments to see all available packages."
        )

    return "\n".join(filtered_lines)


def get_package_modules_markdown(*, package_path: Path) -> str:
    """Scan all Python modules directly in package_path and return AST summary metrics."""
    py_files = sorted(f for f in package_path.glob("*.py") if f.is_file())

    if not py_files:
        return f"No Python modules found in package directory: `{package_path}`"

    package_name = package_path.as_posix()
    lines: list[str] = [
        f"### Package Modules: `{package_name}`",
        f"- **Module Count:** {len(py_files)}",
        "",
        "| Module | LOC | Classes / Functions | Primary Responsibility |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for py_file in py_files:
        try:
            content = py_file.read_text(encoding="utf-8")
            source_lines = content.splitlines()
            loc = len(source_lines)
            tree = ast.parse(content, filename=str(py_file))

            doc = ast.get_docstring(tree) or ""
            doc_summary = ""
            for line in doc.splitlines():
                stripped = line.strip()
                if stripped:
                    doc_summary = stripped
                    break
            if not doc_summary:
                doc_summary = "*(No docstring)*"
            # Truncate docstring if too long for markdown table
            if len(doc_summary) > 75:
                doc_summary = doc_summary[:72] + "..."

            classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
            funcs = [
                node.name
                for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_")
            ]

            symbols_count = f"{len(classes)} classes, {len(funcs)} funcs"
            lines.append(f"| [`{py_file.name}`]({py_file.as_posix()}) | {loc} | {symbols_count} | {doc_summary} |")
        except Exception as exc:
            lines.append(f"| `{py_file.name}` | Error | Error | Parse error: {exc} |")

    return "\n".join(lines)
