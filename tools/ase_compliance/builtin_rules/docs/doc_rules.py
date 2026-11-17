"""Built-in compliance rules for documentation and task workflows (DOC-TSK-001, DOC-GEN-001)."""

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

GERMAN_STOPWORDS = {
    "und",
    "oder",
    "nicht",
    "für",
    "eine",
    "einer",
    "einen",
    "einem",
    "eines",
    "wird",
    "werden",
    "kann",
    "muss",
    "sollte",
    "sollen",
    "dieser",
    "dieses",
    "diesem",
    "diesen",
    "diese",
    "wurde",
    "wurden",
    "beim",
    "zwischen",
    "durch",
    "sowie",
    "jedoch",
    "welche",
    "welcher",
    "welches",
    "bereits",
    "damit",
    "können",
    "müssen",
    "hierbei",
    "dabei",
    "unterstützt",
    "vollständig",
}

STOPWORD_REGEX = re.compile(r"\b(" + "|".join(re.escape(w) for w in sorted(GERMAN_STOPWORDS)) + r")\b", re.IGNORECASE)


class LanguagePolicyRule(TextFileRule):
    """Enforces English language policy across documentation and tasks (DOC-GEN-001)."""

    metadata = RuleMetadata(
        id="DOC-GEN-001",
        title="Mandatory English Language Policy",
        description="All project documentation, specifications, guidelines, and task files must strictly be written in English.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-GEN-001-C-01",
                description="Zero German conversational stopwords in documentation and task prose.",
                check_type="Static",
                reference="LanguagePolicyRule",
            )
        ],
        rationale="A uniform language guarantees accessible international collaboration, prevents cognitive switching overhead, and optimizes LLM tokens.",
        bad_example="Dieser Task wurde erstellt für das neue Feature und muss getestet werden.",
        good_example="This task was created for the new feature and must be tested.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Markdown documentation and task files (excluding archived task logs)."""
        path_str = file_path.as_posix()
        if "archive" in path_str or ".venv" in path_str or "glossary.md" in path_str:
            return False
        return file_path.suffix == ".md" and ("/docs/" in path_str or path_str.startswith("docs/"))

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Detect German conversational words outside code blocks."""
        violations: list[Violation] = []
        in_code_block = False

        for idx, line in enumerate(context.lines, 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block or stripped.startswith("#") or not stripped:
                continue

            # Strip inline code spans
            no_code = re.sub(r"`[^`]*`", "", line)
            matches = STOPWORD_REGEX.findall(no_code)
            if len(matches) >= 2:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=idx,
                        column=1,
                        message=f"German language phrase detected ({', '.join(matches[:3])}).",
                        severity=self.metadata.default_severity,
                        suggestion="Rewrite documentation in English according to the mandatory English language policy.",
                    )
                )

        return violations


class TaskWorkflowRule(TextFileRule):
    """Enforces standardized task document structure and section completeness (DOC-TSK-001)."""

    metadata = RuleMetadata(
        id="DOC-TSK-001",
        title="Task Document Structure and Section Completeness",
        description="Task markdown documents must contain standard Section headers (I. WHAT, II. HOW, III. QA).",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-TSK-001-C-01",
                description="Task document contains Section I, Section II, and Section III headers.",
                check_type="Static",
                reference="TaskWorkflowRule",
            )
        ],
        rationale="Standardized structure enables automated extraction of acceptance criteria, implementation logs, and QA metrics.",
        bad_example="# Task\nSome notes without sections",
        good_example="# TASK-001\n## I. WHAT\n## II. HOW\n## III. QA",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to active and planned task markdown files."""
        path_str = file_path.as_posix()
        if "archive" in path_str or "task_template.md" in path_str:
            return False
        return (
            file_path.suffix == ".md" and "docs/engineering/tasks/" in path_str and file_path.name.startswith("TASK-")
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Check for mandatory section headers."""
        violations: list[Violation] = []
        content = context.content

        required_sections = [
            ("I. WHAT", "## I. WHAT"),
            ("II. HOW", "## II. HOW"),
            ("III. QA", "## III. QA"),
        ]

        for sec_name, header in required_sections:
            if header not in content:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message=f"Mandatory task section '{sec_name}' missing from task document.",
                        severity=self.metadata.default_severity,
                        suggestion=f"Add standard section '{header}' following task_template.md.",
                    )
                )

        return violations


class SpecTestCoverageRule(TextFileRule):
    """Enforces that every IMPLEMENTED spec feature or constraint has Tested: true (DOC-SPC-002)."""

    metadata = RuleMetadata(
        id="DOC-SPC-002",
        title="Specification Implemented Test Coverage",
        description="Every IMPLEMENTED feature or constraint in docs/product/specs/ must have Tested: true.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-SPC-002-C-01",
                description="IMPLEMENTED spec features and constraints must not have Tested: false.",
                check_type="Static",
                reference="SpecTestCoverageRule",
            )
        ],
        rationale="Ensures every implemented specification requirement is backed by at least one automated test.",
        bad_example="- **Status:** IMPLEMENTED\n- **Tested:** false",
        good_example="- **Status:** IMPLEMENTED\n- **Tested:** true",
    )

    _FEATURE_STATUS_RE = re.compile(r"^\s*-\s*\*\*Status:\*\*\s*(\S+)", re.IGNORECASE)
    _FEATURE_TESTED_RE = re.compile(r"^\s*-\s*\*\*Tested:\*\*\s*(\S+)", re.IGNORECASE)
    _TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*IMPLEMENTED\s*\|\s*false\s*\|", re.IGNORECASE)

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to context specification markdown files under docs/product/specs/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".md" and ("docs/product/specs/" in path_str) and file_path.name != "SPEC-OVERVIEW.md"
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Detect IMPLEMENTED features or constraint rows with Tested: false."""
        violations: list[Violation] = []
        current_status: str | None = None

        for idx, line in enumerate(context.lines, 1):
            stripped = line.strip()
            if stripped.startswith("### ") or stripped == "---":
                current_status = None
                continue

            if self._TABLE_ROW_RE.match(line):
                violations.append(
                    self._make_violation(
                        file_path=context.file_path,
                        line=idx,
                        message="IMPLEMENTED constraint row has Tested=false.",
                    )
                )
                continue

            status_match = self._FEATURE_STATUS_RE.match(line)
            if status_match:
                current_status = status_match.group(1).upper()
                continue

            tested_match = self._FEATURE_TESTED_RE.match(line)
            if tested_match and current_status == "IMPLEMENTED" and tested_match.group(1).lower() == "false":
                violations.append(
                    self._make_violation(
                        file_path=context.file_path,
                        line=idx,
                        message="IMPLEMENTED feature has Tested: false.",
                    )
                )

        return violations

    def _make_violation(self, *, file_path: Path, line: int, message: str) -> Violation:
        return Violation(
            rule_id=self.metadata.id,
            file_path=file_path,
            line=line,
            column=1,
            message=message,
            severity=self.metadata.default_severity,
            suggestion="Add @pytest.mark.spec(...) test coverage and set Tested: true.",
        )
