"""Standalone AST Code Inspector CLI for targeted symbol inspection.

Provides fast, token-efficient extraction of function/method signatures,
docstrings, source bodies, and module outlines without requiring large file context loads.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Add scripts directory to sys.path so relative imports work when executed directly
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.ast_extractor import (  # noqa: E402
    get_body_markdown,
    get_module_imports_markdown,
    get_module_outline_markdown,
    get_signature_markdown,
    get_symbol_overview_markdown,
    resolve_file_path,
)
from lib.index_query import (  # noqa: E402
    find_symbol_in_code_index_markdown,
    find_tests_in_test_index_markdown,
    resolve_symbol_file_path,
)
from lib.module_mapper import (  # noqa: E402
    get_module_map_markdown,
    get_package_modules_markdown,
    resolve_package_path,
)
from lib.workspace_search import (  # noqa: E402
    find_callers_markdown,
    find_impact_markdown,
    find_subclasses_markdown,
)


def _handle_symbol_command(*, arg1: str, arg2: str | None) -> str:
    """Handle 'symbol' subcommand with single or double arguments.

    If 2 arguments: arg1 is path, arg2 is symbol.
    If 1 argument: arg1 is symbol, path is auto-resolved via code_index.json.
    """
    if arg2 is not None:
        file_path = resolve_file_path(raw_path=arg1)
        return get_symbol_overview_markdown(file_path=file_path, symbol_name=arg2)

    # 1 argument: arg1 is symbol_name
    symbol_name = arg1
    res = resolve_symbol_file_path(symbol_name=symbol_name)
    if isinstance(res, Path):
        return get_symbol_overview_markdown(file_path=res, symbol_name=symbol_name)
    if isinstance(res, list) and len(res) > 1:
        candidates = "\n".join(f"- `{p}`" for p in res)
        return (
            f"Multiple candidate files found for symbol `{symbol_name}` in `code_index.json`:\n"
            f"{candidates}\n\n"
            f"Please specify the path explicitly: `inspect_ast.py symbol <path> {symbol_name}`"
        )
    return find_symbol_in_code_index_markdown(symbol_name=symbol_name, inspect_direct=True)


def main() -> int:
    """CLI entry point for AST Code Inspector."""
    parser = argparse.ArgumentParser(
        prog="inspect_ast",
        description="Inspect Python AST symbols, signatures, bodies, and outlines without loading entire files.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: outline
    outline_parser = subparsers.add_parser("outline", help="Extract module overview: classes, functions, docstrings.")
    outline_parser.add_argument("path", help="Path to Python file or dotted module notation.")

    # Subcommand: signature
    sig_parser = subparsers.add_parser("signature", help="Extract symbol signature and docstring.")
    sig_parser.add_argument("path", help="Path to Python file or module.")
    sig_parser.add_argument("symbol", help="Symbol name (e.g. MyClass or MyClass.my_method).")

    # Subcommand: symbol (signature + docstring + class methods, with forgiving 1-arg fallback)
    sym_parser = subparsers.add_parser("symbol", help="Extract signature, docstring, and method list.")
    sym_parser.add_argument("arg1", help="Path to Python file or symbol name (if single argument).")
    sym_parser.add_argument("arg2", nargs="?", default=None, help="Symbol name (when arg1 is a path).")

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

    # Subcommand: map (Bird's Eye architecture overview via module_map.md)
    map_parser = subparsers.add_parser("map", help="Display architectural layer groups and packages.")
    map_parser.add_argument("package", nargs="?", default=None, help="Optional package name filter.")

    # Subcommand: modules (Package inventory with metrics and docstrings)
    modules_parser = subparsers.add_parser("modules", help="List modules under a package with LOC and docstrings.")
    modules_parser.add_argument("package", help="Package path or dotted name (e.g. pacframework.core.scene).")

    # Subcommand: imports (Extract module import dependencies)
    imports_parser = subparsers.add_parser("imports", help="Extract imported packages and symbols from a module.")
    imports_parser.add_argument("path", help="Path to Python file or dotted module name.")

    # Subcommand: impact (Refactoring impact across workspace)
    impact_parser = subparsers.add_parser("impact", help="Scan workspace for symbol/attribute references and test fixtures.")
    impact_parser.add_argument("symbol", help="Name of symbol, attribute, or kwarg to search for.")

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
        if args.command == "map":
            print(get_module_map_markdown(package=args.package))
            return 0
        if args.command == "modules":
            pkg_path = resolve_package_path(raw_path=args.package)
            print(get_package_modules_markdown(package_path=pkg_path))
            return 0
        if args.command == "imports":
            file_path = resolve_file_path(raw_path=args.path)
            print(get_module_imports_markdown(file_path=file_path))
            return 0
        if args.command == "impact":
            print(find_impact_markdown(symbol_name=args.symbol))
            return 0
        if args.command == "outline":
            file_path = resolve_file_path(raw_path=args.path)
            print(get_module_outline_markdown(file_path=file_path))
            return 0
        if args.command == "test-func":
            file_path = resolve_file_path(raw_path=args.path)
            print(get_body_markdown(file_path=file_path, symbol_name=args.func_name))
            return 0
        if args.command == "signature":
            file_path = resolve_file_path(raw_path=args.path)
            print(get_signature_markdown(file_path=file_path, symbol_name=args.symbol))
            return 0
        if args.command == "symbol":
            print(_handle_symbol_command(arg1=args.arg1, arg2=args.arg2))
            return 0
        if args.command == "body":
            file_path = resolve_file_path(raw_path=args.path)
            print(get_body_markdown(file_path=file_path, symbol_name=args.symbol))
            return 0
        if args.command == "find":
            print(find_symbol_in_code_index_markdown(symbol_name=args.symbol, inspect_direct=not args.no_inspect))
            return 0
        if args.command == "tests":
            print(find_tests_in_test_index_markdown(target=args.target))
            return 0
        if args.command == "subclasses":
            print(find_subclasses_markdown(search_path=Path(args.path), base_class=args.base_class))
            return 0
        if args.command == "callers":
            print(find_callers_markdown(search_path=Path(args.path), symbol_name=args.symbol))
            return 0
        raise ValueError(f"Unknown command '{args.command}'")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
