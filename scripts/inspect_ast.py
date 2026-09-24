"""Standalone AST Code Inspector CLI for targeted symbol inspection.

Provides fast, token-efficient extraction of function/method signatures,
docstrings, and source bodies without requiring large file context loads.
"""

from __future__ import annotations

import argparse
import ast
import inspect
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
        lines.append("```")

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

    # Subcommand: body
    body_parser = subparsers.add_parser("body", help="Extract symbol source body and line range.")
    body_parser.add_argument("path", help="Path to Python file or module.")
    body_parser.add_argument("symbol", help="Symbol name (e.g. MyClass or MyClass.my_method).")

    args = parser.parse_args()

    try:
        file_path = _resolve_file_path(raw_path=args.path)
        if args.command == "signature":
            output = get_signature_markdown(file_path=file_path, symbol_name=args.symbol)
            print(output)
            return 0
        if args.command == "body":
            output = get_body_markdown(file_path=file_path, symbol_name=args.symbol)
            print(output)
            return 0
        raise ValueError(f"Unknown command '{args.command}'")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
