"""Rule: DOC-GEN-002 Markdown YAML Frontmatter Standardization."""

import re
from pathlib import Path
from typing import Any

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)

VALID_TYPES = {
    "domain",
    "guideline",
    "architecture",
    "prd",
    "requirement",
    "specification",
    "task",
    "userguide",
    "usecase",
    "general",
}

VALID_STATUSES = {
    "draft",
    "planned",
    "under_review",
    "ready_to_implement",
    "in_progress",
    "validating",
    "active",
    "approved",
    "completed",
    "deprecated",
}

VALID_TASK_TYPES = {
    "FEATURE_IMPLEMENTATION",
    "REFACTORING",
    "BUG_FIX",
    "HARNESS_OPTIMIZATION",
    "GENERAL",
}


def parse_frontmatter(*, content: str) -> dict[str, Any] | None:
    """Parse YAML frontmatter without external dependencies."""
    match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.DOTALL)
    if not match:
        return None
    raw_yaml = match.group(1)
    data: dict[str, Any] = {}
    for line in raw_yaml.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val.startswith("[") and val.endswith("]"):
                val = [item.strip().strip("'\"") for item in val[1:-1].split(",") if item.strip()]
            elif (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            data[key] = val
    return data


class MarkdownFrontmatterRule(TextFileRule):
    """Enforces standard YAML frontmatter on all documentation files under docs/."""

    metadata = RuleMetadata(
        id="DOC-GEN-002",
        title="Markdown YAML Frontmatter Standardization",
        description=(
            "All markdown documentation files in docs/ must have valid YAML frontmatter "
            "with id, title, type, and status."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-GEN-002-C-01",
                description="Markdown files in docs/ have valid frontmatter (id, title, type, status).",
                check_type="Static",
                reference="MarkdownFrontmatterRule",
            ),
            CheckItem(
                id="DOC-TSK-002-C-01",
                description="Task documents define standardized task_type.",
                check_type="Static",
                reference="MarkdownFrontmatterRule",
            ),
        ],
        rationale="Guarantees that documentation, requirements, and tasks are machine-parseable.",
        bad_example="# My Doc\nSome text without frontmatter",
        good_example="---\nid: DOC-001\ntitle: My Document\ntype: general\nstatus: active\n---\n# My Document",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to .md files under docs/ excluding README, templates, and archives."""
        path_str = file_path.as_posix()
        if not path_str.endswith(".md"):
            return False
        if not ("docs/" in path_str or path_str.startswith("docs/")):
            return False
        # Ignore non-governed markdown files
        parts = file_path.parts
        if "archive" in parts or "templates" in parts or "reports" in parts:
            return False
        return file_path.name not in (
            "README.md",
            "task_template.md",
            "adr_template.md",
            "domain_rules.md",
            "glossary.md",
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Verify YAML frontmatter fields, types, and values."""
        violations: list[Violation] = []
        frontmatter = parse_frontmatter(content=context.content)

        if not frontmatter:
            return [
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message="Missing or invalid YAML frontmatter.",
                    severity=Severity.ERROR,
                    suggestion="Add YAML frontmatter with id, title, type, status.",
                )
            ]

        # Check required fields
        required = ["id", "title", "type", "status"]
        for field in required:
            if field not in frontmatter or not frontmatter[field]:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message=f"Missing required frontmatter field: '{field}'.",
                        severity=Severity.ERROR,
                    )
                )

        doc_type = frontmatter.get("type", "").lower()
        if doc_type and doc_type not in VALID_TYPES:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=f"Invalid frontmatter type '{doc_type}'. Allowed: {sorted(VALID_TYPES)}.",
                    severity=Severity.ERROR,
                )
            )

        status = frontmatter.get("status", "").lower()
        if status and status not in VALID_STATUSES:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=1,
                    column=1,
                    message=f"Invalid frontmatter status '{status}'. Allowed: {sorted(VALID_STATUSES)}.",
                    severity=Severity.ERROR,
                )
            )

        # Task type check
        if doc_type == "task":
            task_type = frontmatter.get("task_type", "")
            if not task_type or task_type not in VALID_TASK_TYPES:
                violations.append(
                    Violation(
                        rule_id="DOC-TSK-002",
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message=f"Invalid task_type '{task_type}'. Allowed: {sorted(VALID_TASK_TYPES)}.",
                        severity=Severity.ERROR,
                    )
                )

        return violations
