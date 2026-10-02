#!/usr/bin/env python3
"""inspect_arcade.py - Dynamic runtime inspector for the installed Arcade package.

Provides exact symbol signatures, parameter kinds, default values, type annotations,
full docstrings, and live source code inspection directly from the active Python runtime.
Eliminates API hallucination by querying the real package ground-truth.
"""

from __future__ import annotations

import argparse
import importlib
import inspect
import sys
from typing import Any


def resolve_symbol(*, symbol_path: str) -> tuple[Any, str, Any]:
    """Resolve a dotted symbol path (e.g. 'arcade.draw_rect_filled' or 'arcade.camera.Camera2D').

    Args:
        symbol_path: Fully qualified or dotted symbol path.

    Returns:
        Tuple of (resolved_object, symbol_name, parent_module_or_class).

    Raises:
        ValueError: If symbol path is empty.
        ImportError: If base module cannot be imported.
        AttributeError: If attribute does not exist on parent object.
    """
    cleaned = symbol_path.strip()
    if not cleaned:
        raise ValueError("Symbol path cannot be empty.")

    parts = cleaned.split(".")
    mod_index = 1
    current: Any = None

    # Find longest importable module prefix
    while mod_index <= len(parts):
        candidate = ".".join(parts[:mod_index])
        try:
            current = importlib.import_module(candidate)
            mod_index += 1
        except ImportError:
            break

    mod_index -= 1
    if current is None:
        # Fallback: import the first part directly
        current = importlib.import_module(parts[0])
        mod_index = 1

    parent = current
    for part in parts[mod_index:]:
        parent = current
        current = getattr(current, part)

    return current, parts[-1], parent


def format_parameters(*, sig: inspect.Signature) -> list[dict[str, str]]:
    """Format inspect.Signature parameters into a structured dictionary list."""
    rows: list[dict[str, str]] = []
    for param in sig.parameters.values():
        default_str = "<empty>" if param.default is inspect.Parameter.empty else repr(param.default)
        annotation_str = (
            "<empty>"
            if param.annotation is inspect.Parameter.empty
            else getattr(param.annotation, "__name__", str(param.annotation))
        )
        rows.append(
            {
                "name": param.name,
                "kind": param.kind.name,
                "default": default_str,
                "annotation": annotation_str,
            }
        )
    return rows


def _render_signature_section(*, name: str, obj: Any) -> list[str]:
    """Render signature and parameters block for a callable or class."""
    lines: list[str] = []
    try:
        sig = inspect.signature(obj)
        lines.append(f"SIGNATURE: {name}{sig}")
        lines.append("")
        lines.append("PARAMETERS:")
        param_rows = format_parameters(sig=sig)
        if not param_rows:
            lines.append("  (No parameters)")
        else:
            max_name = max(len(r["name"]) for r in param_rows)
            max_kind = max(len(r["kind"]) for r in param_rows)
            for r in param_rows:
                lines.append(
                    f"  - {r['name'].ljust(max_name)} [{r['kind'].ljust(max_kind)}] "
                    f": {r['annotation']} = {r['default']}"
                )
        lines.append("")
    except (ValueError, TypeError) as err:
        lines.append(f"SIGNATURE: <Unavailable: {err}>")
        lines.append("")
    return lines


def _render_doc_section(*, obj: Any, show_doc: bool) -> list[str]:
    """Render docstring summary or full text."""
    lines: list[str] = []
    doc = inspect.getdoc(obj) or "(No docstring available)"
    if show_doc:
        lines.append("DOCSTRING (FULL):")
        lines.append("-" * 70)
        lines.append(doc)
        lines.append("-" * 70)
        lines.append("")
    else:
        first_paragraph = doc.split("\n\n")[0].strip()
        lines.append("DOCSTRING (SUMMARY):")
        lines.append(first_paragraph)
        lines.append("  [Tip: Use --doc for the full docstring]")
        lines.append("")
    return lines


def _render_source_section(*, obj: Any) -> list[str]:
    """Render python source code block."""
    lines: list[str] = []
    lines.append("SOURCE CODE:")
    lines.append("-" * 70)
    try:
        source = inspect.getsource(obj)
        lines.append(source.rstrip())
    except (OSError, TypeError) as err:
        lines.append(f"<Source unavailable: {err}>")
    lines.append("-" * 70)
    lines.append("")
    return lines


def _render_members_section(*, obj: Any) -> list[str]:
    """Render public members listing."""
    lines: list[str] = []
    lines.append("PUBLIC MEMBERS:")
    lines.append("-" * 70)
    members = [m for m in dir(obj) if not m.startswith("_")]
    for m in sorted(members):
        try:
            attr = getattr(obj, m)
            attr_kind = "class" if inspect.isclass(attr) else "callable" if callable(attr) else "attribute"
            lines.append(f"  - {m} ({attr_kind})")
        except Exception:
            lines.append(f"  - {m}")
    lines.append("-" * 70)
    lines.append("")
    return lines


def inspect_symbol(
    *,
    symbol_path: str,
    show_doc: bool = False,
    show_source: bool = False,
    list_members: bool = False,
) -> str:
    """Inspect an arcade symbol and return human- and agent-readable text report.

    Args:
        symbol_path: Dotted symbol path.
        show_doc: Whether to print full docstring.
        show_source: Whether to print python source code.
        list_members: If symbol is a module or class, list all public members.

    Returns:
        Formatted multi-line report string.
    """
    obj, name, _parent = resolve_symbol(symbol_path=symbol_path)
    output: list[str] = []

    is_module = inspect.ismodule(obj)
    is_class = inspect.isclass(obj)
    is_routine = inspect.isroutine(obj)

    if is_module:
        obj_type = "module"
    elif is_class:
        obj_type = "class"
    elif is_routine:
        obj_type = "function/callable"
    else:
        obj_type = type(obj).__name__

    output.append("=" * 70)
    output.append(f"SYMBOL: {symbol_path}")
    output.append(f"TYPE:   {obj_type}")
    output.append("=" * 70)

    if is_class or is_routine:
        output.extend(_render_signature_section(name=name, obj=obj))

    output.extend(_render_doc_section(obj=obj, show_doc=show_doc))

    if show_source:
        output.extend(_render_source_section(obj=obj))

    if list_members:
        output.extend(_render_members_section(obj=obj))

    return "\n".join(output)


def main() -> None:
    """CLI entrypoint for inspect_arcade."""
    parser = argparse.ArgumentParser(
        description="Inspect symbols from the installed Arcade runtime to avoid API hallucinations."
    )
    parser.add_argument("symbol", help="Dotted symbol path (e.g. arcade.draw_rect_filled, arcade.camera.Camera2D)")
    parser.add_argument("--doc", action="store_true", help="Print complete docstring.")
    parser.add_argument("--source", action="store_true", help="Print Python source code.")
    parser.add_argument("--list", action="store_true", help="List public members of class or module.")

    args = parser.parse_args()

    try:
        result = inspect_symbol(
            symbol_path=args.symbol,
            show_doc=args.doc,
            show_source=args.source,
            list_members=args.list,
        )
        print(result)
    except Exception as exc:
        print(f"Error inspecting '{args.symbol}': {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
