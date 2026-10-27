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


def _find_symbol_impact_in_tree(
    *,
    tree: ast.Module,
    symbol_name: str,
    file_path: Path,
    source_lines: list[str],
) -> list[tuple[int, str, str]]:
    """Find AST nodes referencing symbol_name as Call, Attribute, Name, or keyword arg.

    Returns: list of (lineno, kind, snippet).
    """
    matches: list[tuple[int, str, str]] = []

    for node in ast.walk(tree):
        lineno = getattr(node, "lineno", None)
        if lineno is None:
            continue
        line_idx = lineno - 1
        snippet = source_lines[line_idx].strip() if 0 <= line_idx < len(source_lines) else ""

        # 1. Direct function/class instantiation call: MySymbol(...) or obj.my_symbol(...)
        if isinstance(node, ast.Call) and _matches_call_target(func_node=node.func, symbol_name=symbol_name):
            matches.append((lineno, "call/instantiation", snippet))
        # 2. Attribute access: obj.symbol_name
        elif isinstance(node, ast.Attribute) and node.attr == symbol_name:
            matches.append((lineno, "attribute access", snippet))
        # 3. Keyword argument in a call: func(..., symbol_name=val)
        elif isinstance(node, ast.keyword) and node.arg == symbol_name:
            matches.append((lineno, "keyword arg", snippet))
        # 4. Type annotation or standalone Name: x: SymbolName or isinstance(x, SymbolName)
        elif isinstance(node, ast.Name) and node.id == symbol_name and not isinstance(getattr(node, "ctx", None), ast.Store):
            # Only add if not already captured as call target
            matches.append((lineno, "reference/type", snippet))

    # Deduplicate matches on same line
    seen_lines: set[int] = set()
    unique_matches: list[tuple[int, str, str]] = []
    for ln, kind, snip in sorted(matches, key=lambda m: m[0]):
        if ln not in seen_lines:
            seen_lines.add(ln)
            unique_matches.append((ln, kind, snip))

    return unique_matches


def find_impact_markdown(
    *,
    search_paths: list[Path] | None = None,
    symbol_name: str,
) -> str:
    """Scan workspace Python files for refactoring impact of a symbol, attribute, or kwarg.

    Searches across src/, tests/, and demo_game/ by default.
    """
    paths_to_scan = search_paths or [Path("src"), Path("tests"), Path("demo_game")]
    all_files: list[Path] = []
    for p in paths_to_scan:
        if p.is_file():
            all_files.append(p)
        elif p.is_dir():
            all_files.extend(f for f in p.rglob("*.py") if f.is_file())

    results_by_file: dict[str, list[tuple[int, str, str]]] = {}
    total_matches = 0

    for py_file in sorted(all_files):
        try:
            content = py_file.read_text(encoding="utf-8")
            source_lines = content.splitlines()
            tree = ast.parse(content, filename=str(py_file))
        except (SyntaxError, UnicodeDecodeError):
            continue

        file_matches = _find_symbol_impact_in_tree(
            tree=tree,
            symbol_name=symbol_name,
            file_path=py_file,
            source_lines=source_lines,
        )
        if file_matches:
            posix_path = py_file.as_posix()
            results_by_file[posix_path] = file_matches
            total_matches += len(file_matches)

    lines: list[str] = [
        f"### Refactoring Impact for `{symbol_name}`",
        f"- **Total References Found:** {total_matches} across {len(results_by_file)} files",
        "",
    ]

    if not results_by_file:
        lines.append(f"_No references to `{symbol_name}` found in workspace._")
        return "\n".join(lines)

    # Separate production and test impacts for clear readability
    src_files = {f: m for f, m in results_by_file.items() if not f.startswith("tests/")}
    test_files = {f: m for f, m in results_by_file.items() if f.startswith("tests/")}

    if src_files:
        lines.append(f"**Source Modules ({len(src_files)} files):**")
        for f, m_list in src_files.items():
            lines.append(f"- **`{f}`** ({len(m_list)} refs):")
            for lineno, kind, snippet in m_list[:5]:
                lines.append(f"  - [L{lineno}] ({kind}): `{snippet}`")
            if len(m_list) > 5:
                lines.append(f"  - _... and {len(m_list) - 5} more references_")
        lines.append("")

    if test_files:
        lines.append(f"**Test Suites & Fixtures ({len(test_files)} files):**")
        for f, m_list in test_files.items():
            lines.append(f"- **`{f}`** ({len(m_list)} refs):")
            for lineno, kind, snippet in m_list[:5]:
                lines.append(f"  - [L{lineno}] ({kind}): `{snippet}`")
            if len(m_list) > 5:
                lines.append(f"  - _... and {len(m_list) - 5} more references_")

    return "\n".join(lines)

