"""Rule DOC-AST-003: Generic YAML flow coordinate formatting rule."""

from __future__ import annotations

import re
from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)

DEFAULT_YAML_GLOBS: tuple[str, ...] = ("*assets/data/*", "*data/scenes/*")
DEFAULT_COORDINATE_KEYS: tuple[str, ...] = ("waypoints", "walkbox", "polygon", "points", "vertices")
_KEY_LINE_RE = re.compile(r"^(\s*)([A-Za-z0-9_]+)\s*:\s*$")


class YamlFlowCoordinateRule(TextFileRule):
    """Enforces compact flow sequence formatting [x, y] for coordinate lists in YAML files (DOC-AST-003)."""

    metadata = RuleMetadata(
        id="DOC-AST-003",
        title="YAML Flow Coordinate Formatting",
        description=(
            "Coordinate lists in declarative YAML files must use compact flow style [x, y] "
            "instead of multi-line sequences."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-AST-003-C-01",
                description="Coordinate sequence items in configured YAML directories use compact flow style [x, y].",
                check_type="Static",
                reference="YamlFlowCoordinateRule",
            ),
        ],
        rationale="Compact flow coordinates keep declarative data files concise and diff-friendly.",
        bad_example="waypoints:\n  - 100\n  - 200",
        good_example="waypoints:\n  - [100, 200]",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to YAML files under configured data globs."""
        import fnmatch

        norm = file_path.as_posix()
        if not norm.endswith((".yaml", ".yml")):
            return False
        raw = self.config.get("yaml_globs")
        globs = tuple(x for x in raw if isinstance(x, str)) if isinstance(raw, list) else DEFAULT_YAML_GLOBS
        return any(fnmatch.fnmatch(norm, pat) for pat in globs)

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Flag block-style scalar coordinate items under configured coordinate keys."""
        raw_keys = self.config.get("coordinate_keys")
        coord_keys = (
            set(x for x in raw_keys if isinstance(x, str))
            if isinstance(raw_keys, list)
            else set(DEFAULT_COORDINATE_KEYS)
        )

        violations: list[Violation] = []
        active_indent: int | None = None
        for idx, line in enumerate(context.lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            indent = len(line) - len(line.lstrip(" "))
            key_match = _KEY_LINE_RE.match(line)
            if key_match:
                key_name = key_match.group(2)
                active_indent = indent if key_name in coord_keys else None
                continue

            if active_indent is not None:
                if indent <= active_indent and not stripped.startswith("-"):
                    active_indent = None
                    continue
                if stripped.startswith("- ") and not stripped.startswith("- ["):
                    value_part = stripped[2:].strip()
                    if re.fullmatch(r"-?\d+(?:\.\d+)?", value_part):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=idx,
                                column=indent + 1,
                                message=(
                                    "[DOC-AST-003-C-01] Coordinate item uses block sequence instead of flow '[x, y]'."
                                ),
                                suggestion="Format coordinate pairs as compact flow sequences: '- [x, y]'.",
                            )
                        )
        return violations
