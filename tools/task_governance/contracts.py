"""Shared contracts, constants, and markdown helpers for task governance (HRN-TSK-001)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

StageName = Literal["draft", "ready", "archive"]
VALID_STAGES: tuple[str, ...] = ("draft", "ready", "archive")
VALID_TASK_TYPES: tuple[str, ...] = (
    "BUG_FIX",
    "FEATURE_IMPLEMENTATION",
    "REFACTORING",
    "HARNESS_OPTIMIZATION",
    "GENERAL",
)

REQUIRED_TOP_SECTIONS: tuple[str, ...] = (
    "## I. WHAT (Definition & Scope)",
    "## II. HOW (Implementation Log)",
    "## III. QA (Validation & Quality Gate)",
    "## IV. Retrospective & Efficiency Analysis",
    "## V. Post-Implementation & Archiving",
)

BUG_FIX_QA_CHECKBOX = "Reproduction test confirmed failing before fix and passing after fix"
REFACTORING_QA_CHECKBOX = "Existing test suite passes without relaxed assertions (behavior preserved)"
HARNESS_QA_CHECKBOX = "Modified skill, rule, or governance script verified via test or dry-run"
SUBAGENT_AUDIT_QA_CHECKBOX = "Independent read-only subagent audit completed against target spec/invariants/guideline"
SUBAGENT_AUDIT_TASK_TYPES: tuple[str, ...] = (
    "FEATURE_IMPLEMENTATION",
    "REFACTORING",
    "HARNESS_OPTIMIZATION",
)

PLACEHOLDER_PATTERNS: tuple[str, ...] = (
    "[Brief description",
    "[To be elaborated",
    "[To be populated",
    "Criterion 1",
    "<SPEC-ID>",
    "[LL-XXX",
)

TEST_PATH_PATTERN = re.compile(r"(?:demo_game/)?tests/[^\s`'\")]+\.py")
WP1_HEADER_PATTERN = re.compile(r"(?:^|\n)\s*-\s*(?:\[[ xX]\]\s*)?\*\*WP1\b", re.IGNORECASE)
WP1_CHECKED_PATTERN = re.compile(r"(?:^|\n)\s*-\s*\[[xX]\]\s*\*\*WP1\b", re.IGNORECASE)
CHECKBOX_PATTERN = re.compile(r"^\s*-\s*\[([ xX])\]\s+(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class ValidationIssue:
    """Single deterministic governance violation discovered in a task document."""

    code: str
    message: str
    stage: str
    line: int = 1


@dataclass
class ValidationResult:
    """Aggregated validation result for a task document at a given lifecycle stage."""

    task_path: Path
    stage: str
    task_type: str | None
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return True when no validation issues were recorded."""
        return len(self.issues) == 0


def extract_section(*, content: str, heading: str, prefix_match: bool = False) -> str:
    """Extract markdown content under a heading until the next heading of same or higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    lines = content.splitlines()
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped == heading or (prefix_match and stripped.startswith(heading)):
            start_idx = idx + 1
            break
    if start_idx is None:
        return ""

    collected: list[str] = []
    heading_prefix = re.compile(rf"^#{{1,{level}}}\s+")
    for line in lines[start_idx:]:
        if heading_prefix.match(line.strip()):
            break
        collected.append(line)
    return "\n".join(collected).strip()


def parse_spec_matrix_rows(*, matrix_block: str) -> list[tuple[str, str, str, str, str, str]]:
    """Parse markdown data rows from the Spec Traceability Matrix table."""
    rows: list[tuple[str, str, str, str, str, str]] = []
    for raw_line in matrix_block.splitlines():
        line = raw_line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 6:
            continue
        first = cells[0].strip("` ")
        if first.lower() == "spec id" or set(first) <= {"-", ":"}:
            continue
        rows.append((first, cells[1], cells[2], cells[3], cells[4], cells[5]))
    return rows


def has_checked_box(*, section: str, substring: str) -> bool:
    """Return True if section contains a ticked checkbox line matching substring."""
    for state, text in CHECKBOX_PATTERN.findall(section):
        if state.lower() == "x" and substring.lower() in text.lower():
            return True
    return False
