"""Core data model and base rule protocols for ase-compliance."""

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

PROJECT_RULE_PREFIX: str = "P-"


class Severity(StrEnum):
    """Diagnostic severity levels."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class LifecycleStage(StrEnum):
    """Canonical development lifecycle stages for stage-aware compliance execution."""

    DRAFT = "draft"
    READY = "ready"
    QA = "qa"
    ARCHIVE = "archive"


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
    stages: tuple[LifecycleStage, ...] = (LifecycleStage.QA,)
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

    @property
    def effective_stages(self) -> tuple[LifecycleStage, ...]:
        """Return active lifecycle stages, honoring optional config override."""
        raw_stages = self.config.get("stages")
        if isinstance(raw_stages, list | tuple):
            parsed: list[LifecycleStage] = []
            for item in raw_stages:
                if isinstance(item, LifecycleStage):
                    parsed.append(item)
                elif isinstance(item, str):
                    try:
                        parsed.append(LifecycleStage(item.strip().lower()))
                    except ValueError:
                        continue
            if parsed:
                return tuple(parsed)
        return self.metadata.stages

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

    def render_as_markdown(self, *, heading_level: int = 2) -> str:
        """Renders the rule into canonical Markdown for guidelines documentation."""
        meta = self.metadata
        title_prefix = "#" * heading_level
        sub_prefix = "#" * (heading_level + 1)
        md = [
            f"{title_prefix} {meta.id} {meta.title}",
            f"**Description:** {meta.description}",
        ]
        if meta.rationale:
            md.extend(["", f"**Rationale:** {meta.rationale}"])

        if meta.checks:
            md.extend(
                [
                    "",
                    f"{sub_prefix} Checklist",
                    "| ID | Description | Type | Reference |",
                    "| :--- | :--- | :--- | :--- |",
                ]
            )
            for c in meta.checks:
                md.append(f"| {c.id} | {c.description} | {c.check_type} | {c.reference} |")

        if meta.bad_example or meta.good_example:
            md.extend(["", f"{sub_prefix} Examples"])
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
            "stages": [s.value for s in self.effective_stages],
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
