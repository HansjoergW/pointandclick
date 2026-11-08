"""Reporters and formatters for diagnostics, JSON, and guideline Markdown."""

import json

from tools.ase_compliance.core.rule import BaseRule, Violation


class DiagnosticReporter:
    """Formats violations into standard compiler diagnostics, JSON, and summary tables."""

    @staticmethod
    def format_text(*, violations: list[Violation]) -> str:
        """Render violations into compiler-compatible single-line diagnostics."""
        if not violations:
            return ""
        return "\n".join(v.to_cli_string() for v in violations)

    @staticmethod
    def format_json(*, violations: list[Violation]) -> str:
        """Render violations into machine-readable JSON."""
        data = [
            {
                "rule_id": v.rule_id,
                "file_path": str(v.file_path),
                "line": v.line,
                "column": v.column,
                "message": v.message,
                "severity": v.severity.value,
                "suggestion": v.suggestion,
            }
            for v in violations
        ]
        return json.dumps(data, indent=2)

    @staticmethod
    def render_markdown_documentation(*, rules: list[BaseRule]) -> str:
        """Generate combined Markdown documentation for a list of rules."""
        if not rules:
            return ""

        sorted_rules = sorted(rules, key=lambda r: r.metadata.id)
        docs = [r.render_as_markdown() for r in sorted_rules]
        return "\n\n---\n\n".join(docs)
