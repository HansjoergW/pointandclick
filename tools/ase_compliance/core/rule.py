"""Core data model and base rule protocols for ase-compliance."""

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class Severity(StrEnum):
    """Diagnostic severity levels."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class CheckItem:
    """Atomic checklist verification item mapping to engineering guidelines."""

    id: str
    description: str
    check_type: str = "Static"
    reference: str = ""


@dataclass(frozen=True)
class RuleMetadata:
    """Canonical specification and metadata for a compliance rule."""

    id: str
    title: str
    description: str
    category: str
    default_severity: Severity = Severity.ERROR
    checks: list[CheckItem] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    rationale: str = ""
    good_example: str = ""
    bad_example: str = ""


@dataclass(frozen=True)
class Violation:
    """Concrete violation detected during inspection."""

    rule_id: str
    file_path: Path
    line: int
    column: int
    message: str
    severity: Severity = Severity.ERROR
    suggestion: str | None = None

    def to_cli_string(self) -> str:
        """Compiler-compatible standard diagnostic format."""
        diag = f"{self.file_path}:{self.line}:{self.column}: [{self.rule_id}] ({self.severity.value}) {self.message}"
        if self.suggestion:
            diag += f" -> Suggestion: {self.suggestion}"
        return diag


class BaseRule:
    """Base interface for all compliance rules supporting composable lifecycle hooks."""

    metadata: RuleMetadata

    def __init__(self, *, config: dict[str, Any] | None = None) -> None:
        """Initialize the rule with optional configuration dict."""
        self.config: dict[str, Any] = config or {}

    def applies_to(self, *, file_path: Path) -> bool:
        """Determines if this rule should inspect the given file path.

        Defaults to True. Subclasses can filter by extension, directory, or pattern.
        """
        return True

    def check_text(self, *, context: Any) -> list[Violation]:
        """Hook 1: Inspect raw file content (runs across all files)."""
        return []

    def check_ast(self, *, context: Any) -> list[Violation]:
        """Hook 2: Inspect parsed Python AST (only runs on valid .py files)."""
        return []

    def check_project(self, *, context: Any) -> list[Violation]:
        """Hook 3: Inspect whole-project graph, index files, or cross-file references."""
        return []

    def render_as_markdown(self) -> str:
        """Renders the rule into canonical Markdown for guidelines documentation."""
        meta = self.metadata
        md = [
            f"## {meta.id} {meta.title}",
            f"**Description:** {meta.description}",
        ]
        if meta.rationale:
            md.extend(["", f"**Rationale:** {meta.rationale}"])

        if meta.checks:
            md.extend(
                [
                    "",
                    "### Checklist",
                    "| ID | Description | Type | Reference |",
                    "| :--- | :--- | :--- | :--- |",
                ]
            )
            for c in meta.checks:
                md.append(f"| {c.id} | {c.description} | {c.check_type} | {c.reference} |")

        if meta.bad_example or meta.good_example:
            md.extend(["", "### Examples"])
            if meta.bad_example:
                md.extend(["❌ **Incorrect:**", "```python", meta.bad_example.strip(), "```"])
            if meta.good_example:
                md.extend(["✅ **Correct:**", "```python", meta.good_example.strip(), "```"])

        return "\n".join(md)

    def to_dict(self) -> dict[str, Any]:
        """Serialize rule metadata and configuration into a JSON-compatible dictionary."""
        return {
            "id": self.metadata.id,
            "title": self.metadata.title,
            "description": self.metadata.description,
            "category": self.metadata.category,
            "default_severity": self.metadata.default_severity.value,
            "rationale": self.metadata.rationale,
            "tags": list(self.metadata.tags),
            "checks": [
                {
                    "id": c.id,
                    "description": c.description,
                    "type": c.check_type,
                    "reference": c.reference,
                }
                for c in self.metadata.checks
            ],
            "config": self.config,
        }


class TextFileRule(BaseRule):
    """Convenience base class for rules implementing only text inspections."""

    pass


class ASTFileRule(BaseRule):
    """Convenience base class for rules implementing only AST inspections."""

    def applies_to(self, *, file_path: Path) -> bool:
        """Defaults to inspecting only .py files."""
        return file_path.suffix == ".py"


class ProjectRule(BaseRule):
    """Convenience base class for rules implementing only whole-project inspections."""

    pass
