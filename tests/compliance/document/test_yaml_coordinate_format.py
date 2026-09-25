"""Compliance tests for YAML coordinate flow formatting (DOC-AST-003)."""

import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("DOC-AST-003-C-01")
def test_yaml_coordinate_flow_format() -> None:
    """Verifies that YAML/YML files adhere to the DOC-AST-003 guideline:

    All 2D coordinate pairs must be represented as compact flow sequences [x, y],
    and nested multi-line block lists (- - <num>) are strictly forbidden.
    """
    yaml_files = list(PROJECT_ROOT.glob("**/*.yaml")) + list(PROJECT_ROOT.glob("**/*.yml"))
    # Exclude virtual environments, caches, and vendor/hidden dirs
    yaml_files = [
        f
        for f in yaml_files
        if ".venv" not in f.parts
        and ".pytest_cache" not in f.parts
        and ".git" not in f.parts
        and "node_modules" not in f.parts
    ]

    # Pattern detecting nested block list with numbers, e.g. "  - - 296" or "- - 100"
    nested_block_pattern = re.compile(r"^\s*-\s+-\s+[-+]?[0-9]+(\.[0-9]+)?\s*$", re.MULTILINE)

    violations: list[str] = []

    for yaml_path in yaml_files:
        try:
            content = yaml_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, line in enumerate(content.splitlines(), start=1):
            if nested_block_pattern.match(line):
                rel_path = yaml_path.relative_to(PROJECT_ROOT)
                violations.append(
                    f"{rel_path}:{line_no}: Found forbidden nested block coordinate '{line.strip()}'. "
                    f"Use flow sequence '[x, y]' instead."
                )

    if violations:
        message = "DOC-AST-003 Violation: Found multi-line nested block coordinates in YAML files:\n" + "\n".join(
            violations
        )
        pytest.fail(message)
