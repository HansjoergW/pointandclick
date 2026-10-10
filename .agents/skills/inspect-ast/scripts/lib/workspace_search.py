"""Workspace AST traversal functions: finding subclasses and call sites."""

from __future__ import annotations

import ast
from pathlib import Path


def _matches_base_name(*, base_node: ast.expr, target_base: str) -> bool:
    """Check if an AST base expression matches the target base class name."""
    if isinstance(base_node, ast.Name):
        return base_node.id == target_base
    if isinstance(base_node, ast.Attribute):
        return base_node.attr == target_base
    return False


def _find_subclasses_in_tree(*, tree: ast.Module, base_class: str, file_path: Path) -> list[tuple[str, Path, int]]:
    """Find all classes in an AST tree inheriting from base_class."""
    found: list[tuple[str, Path, int]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for base in node.bases:
            if _matches_base_name(base_node=base, target_base=base_class):
                found.append((node.name, file_path, node.lineno))
                break
    return found


def find_subclasses_markdown(*, search_path: Path, base_class: str) -> str:
    """Scan all Python files under search_path for classes inheriting from base_class."""
    matches: list[tuple[str, Path, int]] = []

    files = [search_path] if search_path.is_file() else list(search_path.rglob("*.py"))
    for py_file in sorted(files):
        try:
            content = py_file.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=str(py_file))
        except (SyntaxError, UnicodeDecodeError):
            continue
        matches.extend(_find_subclasses_in_tree(tree=tree, base_class=base_class, file_path=py_file))

    lines: list[str] = [
        f"### Subclasses of `{base_class}`",
        f"- **Search Path:** `{search_path}`",
        f"- **Matches Found:** {len(matches)}",
        "",
    ]
    if not matches:
        lines.append(f"_No subclasses of `{base_class}` found._")
    else:
        for class_name, file_path, lineno in matches:
            lines.append(f"- **`{class_name}`** -> `{file_path}` [L{lineno}]")

    return "\n".join(lines)


def _matches_call_target(*, func_node: ast.expr, symbol_name: str) -> bool:
    """Check if a Call node target matches the queried symbol name."""
    if isinstance(func_node, ast.Name):
        return func_node.id == symbol_name
    if isinstance(func_node, ast.Attribute):
        return func_node.attr == symbol_name
    return False


def find_callers_markdown(*, search_path: Path, symbol_name: str) -> str:
    """Scan Python files under search_path for AST Call sites of symbol_name."""
    matches: list[tuple[Path, int, str]] = []

    files = [search_path] if search_path.is_file() else list(search_path.rglob("*.py"))
    for py_file in sorted(files):
        try:
            content = py_file.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=str(py_file))
            source_lines = content.splitlines()
        except (SyntaxError, UnicodeDecodeError):
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _matches_call_target(func_node=node.func, symbol_name=symbol_name):
                line_idx = node.lineno - 1
                snippet = source_lines[line_idx].strip() if 0 <= line_idx < len(source_lines) else ""
                matches.append((py_file, node.lineno, snippet))

    lines: list[str] = [
        f"### Callers of `{symbol_name}`",
        f"- **Search Path:** `{search_path}`",
        f"- **Call Sites Found:** {len(matches)}",
        "",
    ]
    if not matches:
        lines.append(f"_No call sites found for `{symbol_name}`._")
    else:
        for file_path, lineno, snippet in matches:
            lines.append(f"- `{file_path}` [L{lineno}]: `{snippet}`")

    return "\n".join(lines)
