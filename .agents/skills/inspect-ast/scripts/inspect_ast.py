"""Standalone AST Code Inspector CLI for targeted symbol inspection.

Provides fast, token-efficient extraction of function/method signatures,
docstrings, and source bodies without requiring large file context loads.
"""

from __future__ import annotations

import argparse
import ast
import inspect
import json
import sys
from pathlib import Path


def _resolve_file_path(*, raw_path: str) -> Path:
    """Resolve file path or module path to an existing Python file."""
    path = Path(raw_path)
    if path.is_file():
        return path
    if path.suffix != ".py":
        py_cand = path.with_suffix(".py")
        if py_cand.is_file():
            return py_cand
    # Check if raw_path is dotted module notation, e.g. pacframework.core.engine
    module_path = Path(*raw_path.split("."))
    if module_path.with_suffix(".py").is_file():
        return module_path.with_suffix(".py")
    raise FileNotFoundError(f"Python source file not found: '{raw_path}'")


SymbolNode = ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef


def _find_method_in_class(*, class_node: ast.ClassDef, method_name: str) -> tuple[SymbolNode, str | None]:
    """Find a method node and its docstring in a ClassDef."""
    for sub_node in class_node.body:
        if isinstance(sub_node, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub_node.name == method_name:
            doc = ast.get_docstring(sub_node)
            return sub_node, doc
    raise ValueError(f"Method '{method_name}' not found in class '{class_node.name}'.")


def _find_symbol_node(
    *,
    tree: ast.Module,
    symbol_name: str,
) -> tuple[SymbolNode, str | None]:
    """Locate symbol node (FunctionDef, AsyncFunctionDef, ClassDef) in AST tree.

    Supports top-level symbols ('my_func') and class methods ('MyClass.my_method').
    """
    parts = symbol_name.split(".")
    if len(parts) == 1:
        target = parts[0]
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == target:
                doc = ast.get_docstring(node)
                return node, doc
        raise ValueError(f"Symbol '{symbol_name}' not found in module.")

    if len(parts) == 2:
        class_name, method_name = parts
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                return _find_method_in_class(class_node=node, method_name=method_name)
        raise ValueError(f"Class '{class_name}' not found in module.")

    raise ValueError(f"Unsupported symbol path nesting: '{symbol_name}'")


def _format_signature_header(*, node: SymbolNode, source_lines: list[str]) -> str:
    """Extract signature header lines up to the colon / docstring start."""
    start_line = node.lineno - 1  # 0-indexed
    # If the node has body statements, the header ends before or at the first body statement
    if node.body:
        first_body_line = node.body[0].lineno - 1
        raw_slice = source_lines[start_line:first_body_line]
        # Clean lines: stop when colon is reached
        clean_lines: list[str] = []
        for line in raw_slice:
            clean_lines.append(line)
        header = "\n".join(clean_lines).rstrip()
        if header.endswith(":"):
            return header
        # If the colon was on the last slice line or just before, ensure closing colon
        if not header.endswith(":"):
            # Check line right before body
            for idx in range(first_body_line - 1, start_line - 1, -1):
                if ":" in source_lines[idx]:
                    return "\n".join(source_lines[start_line : idx + 1]).rstrip()
        return header

    # Fallback if no body
    return source_lines[start_line].strip()


def get_signature_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract symbol signature, parameter types, return types, and docstrings."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, docstring = _find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    sig_header = _format_signature_header(node=node, source_lines=source_lines)

    lines: list[str] = [
        f"### Symbol: `{symbol_name}`",
        f"- **File:** `{file_path}` [L{node.lineno}]",
        "```python",
        sig_header,
        "```",
    ]

    if docstring:
        clean_doc = inspect.cleandoc(docstring)
        lines.append("\n**Docstring:**\n```markdown")
        lines.append(clean_doc)
    return "\n".join(lines)


def get_symbol_overview_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract symbol signature, docstrings, line range, and for classes: list of methods."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, docstring = _find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    sig_header = _format_signature_header(node=node, source_lines=source_lines)
    start_line = node.lineno
    end_line = getattr(node, "end_lineno", start_line)

    lines: list[str] = [
        f"### Symbol: `{symbol_name}` [L{start_line}-L{end_line}]",
        f"- **File:** `{file_path}`",
        "```python",
        sig_header,
        "```",
    ]

    if docstring:
        clean_doc = inspect.cleandoc(docstring)
        lines.append("\n**Docstring:**\n```markdown")
        lines.append(clean_doc)
        lines.append("```")

    if isinstance(node, ast.ClassDef):
        methods: list[str] = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                item_end = getattr(item, "end_lineno", item.lineno)
                methods.append(f"- `{item.name}` [L{item.lineno}-L{item_end}]")
        if methods:
            lines.append("\n**Methods & Functions:**")
            lines.extend(methods)

    return "\n".join(lines)


def _load_code_index(*, root_path: Path | None = None) -> dict[str, object]:
    """Load code_index.json from docs/product/architecture/."""
    candidates = [
        Path("docs/product/architecture/code_index.json"),
        Path.cwd() / "docs" / "product" / "architecture" / "code_index.json",
    ]
    if root_path:
        candidates.insert(0, root_path / "docs" / "product" / "architecture" / "code_index.json")

    for cand in candidates:
        if cand.is_file():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {}


def _load_test_index(*, root_path: Path | None = None) -> dict[str, object]:
    """Load test_index.json from docs/product/architecture/."""
    candidates = [
        Path("docs/product/architecture/test_index.json"),
        Path.cwd() / "docs" / "product" / "architecture" / "test_index.json",
    ]
    if root_path:
        candidates.insert(0, root_path / "docs" / "product" / "architecture" / "test_index.json")

    for cand in candidates:
        if cand.is_file():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {}


def find_symbol_in_code_index_markdown(*, symbol_name: str, inspect_direct: bool = True) -> str:
    """Find which module defines symbol_name using code_index.json and optionally inspect it."""
    index = _load_code_index()
    modules = index.get("modules", {}) if isinstance(index, dict) else {}

    matches: list[tuple[str, str, str]] = []
    for mod_path, mod_info in modules.items():
        if not isinstance(mod_info, dict):
            continue
        symbols = mod_info.get("symbols", [])
        if symbol_name in symbols:
            matches.append((str(mod_path), str(mod_info.get("layer", "unknown")), str(mod_info.get("summary", ""))))

    if not matches:
        return f"Error: Symbol '{symbol_name}' was not found in codebase index (`code_index.json`)."

    lines: list[str] = [
        f"### Codebase Index Matches for `{symbol_name}`",
        f"- **Matches Found:** {len(matches)}",
        "",
    ]
    for mod_path, layer, summary in matches:
        summary_str = f" - _{summary}_" if summary else ""
        lines.append(f"- **`{mod_path}`** (Layer: `{layer}`){summary_str}")

    # If single match or inspect_direct is True, print the symbol details directly
    if inspect_direct and len(matches) == 1:
        first_path = Path(matches[0][0])
        if first_path.is_file():
            lines.append("\n---\n")
            try:
                lines.append(get_symbol_overview_markdown(file_path=first_path, symbol_name=symbol_name))
            except Exception as exc:
                lines.append(f"_Could not extract symbol AST details: {exc}_")

    return "\n".join(lines)


def find_tests_in_test_index_markdown(*, target: str) -> str:
    """Find tests matching target module path, test file, or symbol using test_index.json."""
    index = _load_test_index()
    tests = index.get("tests", {}) if isinstance(index, dict) else {}

    # Target normalization (e.g. src/pacframework/foo/bar.py -> test_bar)
    normalized_target = target.replace("\\", "/")
    stem = Path(normalized_target).stem
    if stem.startswith("test_"):
        stem = stem[5:]

    matched_files: dict[str, list[str]] = {}

    for test_file, test_info in tests.items():
        if not isinstance(test_info, dict):
            continue
        test_file_norm = str(test_file).replace("\\", "/")
        test_cases = test_info.get("test_cases", [])
        matched_cases: list[str] = []

        # 1. Direct path or stem match
        if (
            normalized_target in test_file_norm
            or f"test_{stem}" in test_file_norm
            or stem.lower() in test_file_norm.lower()
        ):
            matched_cases.extend(str(tc) for tc in test_cases)
        else:
            # 2. Match within test case names
            for tc in test_cases:
                tc_str = str(tc)
                if target.lower() in tc_str.lower() or stem.lower() in tc_str.lower():
                    matched_cases.append(tc_str)

        if matched_cases:
            matched_files[test_file_norm] = sorted(set(matched_cases))

    lines: list[str] = [
        f"### Test Mapping for `{target}`",
        f"- **Covering Test Files Found:** {len(matched_files)}",
        "",
    ]

    if not matched_files:
        lines.append(f"_No matching tests found in `test_index.json` for `{target}`._")
    else:
        for t_file, cases in matched_files.items():
            lines.append(f"- **`{t_file}`** ({len(cases)} test cases)")
            for case in cases[:10]:
                lines.append(f"  - `{case}`")
            if len(cases) > 10:
                lines.append(f"  - _... and {len(cases) - 10} more test cases_")

    return "\n".join(lines)


def get_body_markdown(*, file_path: Path, symbol_name: str) -> str:
    """Extract exact source code lines for a given symbol."""
    content = file_path.read_text(encoding="utf-8")
    tree = ast.parse(content, filename=str(file_path))
    node, _ = _find_symbol_node(tree=tree, symbol_name=symbol_name)
    source_lines = content.splitlines()

    start_line = node.lineno
    end_line = getattr(node, "end_lineno", start_line)

    body_slice = source_lines[start_line - 1 : end_line]
    body_text = "\n".join(body_slice)

    lines: list[str] = [
        f"### Symbol Body: `{symbol_name}` [L{start_line}-L{end_line}]",
        f"- **File:** `{file_path}`",
        "```python",
        body_text,
        "```",
    ]
    return "\n".join(lines)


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


def main() -> int:
    """CLI entry point for AST Code Inspector."""
    parser = argparse.ArgumentParser(
        prog="inspect_ast",
        description="Inspect Python AST symbols, signatures, and bodies without loading entire files.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: signature
    sig_parser = subparsers.add_parser("signature", help="Extract symbol signature and docstring.")
    sig_parser.add_argument("path", help="Path to Python file or module.")
    sig_parser.add_argument("symbol", help="Symbol name (e.g. MyClass or MyClass.my_method).")

    # Subcommand: symbol (richer alias: signature + docstring + class methods)
    sym_parser = subparsers.add_parser("symbol", help="Extract signature, docstring, and method list.")
    sym_parser.add_argument("path", help="Path to Python file or module.")
    sym_parser.add_argument("symbol", help="Symbol name (e.g. MyClass or MyClass.my_method).")

    # Subcommand: body
    body_parser = subparsers.add_parser("body", help="Extract symbol source body and line range.")
    body_parser.add_argument("path", help="Path to Python file or module.")
    body_parser.add_argument("symbol", help="Symbol name (e.g. MyClass or MyClass.my_method).")

    # Subcommand: find (global lookup via code_index.json)
    find_parser = subparsers.add_parser("find", help="Find which module defines a symbol via code_index.json.")
    find_parser.add_argument("symbol", help="Name of the symbol to find.")
    find_parser.add_argument(
        "--no-inspect",
        action="store_true",
        help="Only display matching module paths without inspecting symbol signature.",
    )

    # Subcommand: tests (test lookup via test_index.json)
    tests_parser = subparsers.add_parser("tests", help="Find covering tests for a symbol or module in test_index.json.")
    tests_parser.add_argument("target", help="Module path, test file name, or symbol name.")

    # Subcommand: subclasses
    sub_parser = subparsers.add_parser("subclasses", help="Find all subclasses inheriting from a base class.")
    sub_parser.add_argument("base_class", help="Name of the base class.")
    sub_parser.add_argument("--path", default="src", help="Directory or file path to search (default: src).")

    # Subcommand: callers
    callers_parser = subparsers.add_parser("callers", help="Find all AST call sites of a symbol.")
    callers_parser.add_argument("symbol", help="Name of the function or method.")
    callers_parser.add_argument("--path", default="src", help="Directory or file path to search (default: src).")

    # Subcommand: test-func
    test_func_parser = subparsers.add_parser(
        "test-func",
        help="Extract a test function body directly from a test file to avoid full-file inspection.",
    )
    test_func_parser.add_argument("path", help="Path to test file (e.g. tests/.../test_editor.py).")
    test_func_parser.add_argument("func_name", help="Name of the test function (e.g. test_cli_editor_help).")

    args = parser.parse_args()

    try:
        if args.command == "test-func":
            file_path = _resolve_file_path(raw_path=args.path)
            output = get_body_markdown(file_path=file_path, symbol_name=args.func_name)
            print(output)
            return 0

        if args.command == "signature":
            file_path = _resolve_file_path(raw_path=args.path)
            output = get_signature_markdown(file_path=file_path, symbol_name=args.symbol)
            print(output)
            return 0
        if args.command == "symbol":
            file_path = _resolve_file_path(raw_path=args.path)
            output = get_symbol_overview_markdown(file_path=file_path, symbol_name=args.symbol)
            print(output)
            return 0
        if args.command == "body":
            file_path = _resolve_file_path(raw_path=args.path)
            output = get_body_markdown(file_path=file_path, symbol_name=args.symbol)
            print(output)
            return 0
        if args.command == "find":
            output = find_symbol_in_code_index_markdown(symbol_name=args.symbol, inspect_direct=not args.no_inspect)
            print(output)
            return 0
        if args.command == "tests":
            output = find_tests_in_test_index_markdown(target=args.target)
            print(output)
            return 0
        if args.command == "subclasses":
            search_path = Path(args.path)
            output = find_subclasses_markdown(search_path=search_path, base_class=args.base_class)
            print(output)
            return 0
        if args.command == "callers":
            search_path = Path(args.path)
            output = find_callers_markdown(search_path=search_path, symbol_name=args.symbol)
            print(output)
            return 0
        raise ValueError(f"Unknown command '{args.command}'")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
