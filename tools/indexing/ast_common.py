"""Common AST parsing and filesystem helpers for indexing tools."""

from __future__ import annotations

import ast
from pathlib import Path


def parse_python_file(*, file_path: Path) -> ast.Module | None:
    """Parse a python file into an AST module or return None on syntax errors."""
    try:
        source = file_path.read_text(encoding="utf-8")
        return ast.parse(source, filename=str(file_path))
    except (SyntaxError, UnicodeDecodeError, OSError):
        return None


def get_first_docstring_line(*, docstring: str | None) -> str:
    """Extract and clean the first summary line of a docstring."""
    if not docstring:
        return ""
    lines = [line.strip() for line in docstring.strip().splitlines() if line.strip()]
    return lines[0] if lines else ""


def determine_subsystem(*, rel_path: Path) -> str:
    """Determine the subsystem name based on relative path parts."""
    parts = rel_path.parts
    if len(parts) >= 2 and parts[0] == "src":
        if parts[1] == "pacdesigner":
            return "designer"
        if parts[1] == "pacframework" and len(parts) >= 3:
            return parts[2]
        return parts[1]
    if len(parts) >= 2 and parts[0] == "tests":
        return parts[1]
    return "root"
