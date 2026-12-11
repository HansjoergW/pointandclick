"""Reporters and formatters for diagnostics, JSON, and guideline Markdown."""

import json

from tools.ase_compliance.core.rule import PROJECT_RULE_PREFIX, BaseRule, Violation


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
    def render_markdown_documentation(*, rules: list[BaseRule], heading_level: int = 2) -> str:
        """Generate combined Markdown documentation for a list of rules."""
        if not rules:
            return ""

        sorted_rules = sorted(rules, key=lambda r: r.metadata.id)
        docs = [r.render_as_markdown(heading_level=heading_level) for r in sorted_rules]
        return "\n\n---\n\n".join(docs)

    @staticmethod
    def render_category_guidelines(*, rules: list[BaseRule]) -> dict[str, str]:
        """Render split-by-category guideline Markdown files with YAML frontmatter.

        Rules within each category are partitioned into Built-in Framework Rules
        and Project-Specific Rules (based on ``PROJECT_RULE_PREFIX``), omitting
        empty subsections.

        Returns:
            Mapping from category filename (e.g. ``docs.md``) to LF-normalized
            Markdown content including standardized YAML frontmatter.
        """
        categories_map: dict[str, list[BaseRule]] = {}
        for rule in rules:
            cat = rule.metadata.category
            categories_map.setdefault(cat, []).append(rule)

        rendered: dict[str, str] = {}
        for cat, cat_rules in sorted(categories_map.items()):
            frontmatter = (
                f"---\n"
                f"id: GDL-{cat.upper()}\n"
                f"title: {cat.capitalize()} Guidelines\n"
                f"type: guideline\n"
                f"status: active\n"
                f"description: Automatically generated compliance guidelines for category {cat}.\n"
                f"tags: [guidelines, compliance, {cat}]\n"
                f"---\n\n"
            )
            builtin_rules = [r for r in cat_rules if not r.metadata.id.startswith(PROJECT_RULE_PREFIX)]
            project_rules = [r for r in cat_rules if r.metadata.id.startswith(PROJECT_RULE_PREFIX)]

            sections: list[str] = []
            if builtin_rules:
                builtin_md = DiagnosticReporter.render_markdown_documentation(
                    rules=builtin_rules,
                    heading_level=3,
                )
                sections.append(f"## Built-in Framework Rules\n\n{builtin_md}")
            if project_rules:
                project_md = DiagnosticReporter.render_markdown_documentation(
                    rules=project_rules,
                    heading_level=3,
                )
                sections.append(f"## Project-Specific Rules\n\n{project_md}")

            md_content = "\n\n---\n\n".join(sections)
            rendered[f"{cat}.md"] = (frontmatter + md_content + "\n").replace("\r\n", "\n")

        return rendered
