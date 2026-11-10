"""Rule DOC-GEN-001: Markdown SVG embedding rules."""

from pathlib import Path
import re

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class MarkdownSvgProhibitionRule(TextFileRule):
    """Enforces DOC-GEN-001 SVG embedding guidelines in markdown documents."""

    metadata = RuleMetadata(
        id="DOC-GEN-001",
        title="Markdown SVG Embedding Policy",
        description="Verify SVG graphics in Markdown are directly embedded without code-block wrapping or blank lines.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-GEN-001-C-01",
                description="SVGs must be directly embedded without code blocks or internal blank lines.",
                check_type="Static",
                reference="MarkdownSvgProhibitionRule",
            )
        ],
        rationale="Markdown renderers fail to display SVGs if wrapped in code blocks or disrupted by blank lines.",
        bad_example="```xml\n<svg>\n\n</svg>\n```",
        good_example="<svg>\n<path .../>\n</svg>",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        if not norm.endswith(".md"):
            return False
        if any(part in norm for part in (".venv", ".pytest_cache", "docs/engineering", "docs/domain", ".agents")):
            return False
        return True

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        content = context.content

        # Rule 1: SVG inside code blocks
        code_blocks = re.findall(r"```[a-zA-Z0-9]*\n(.*?)\n```", content, re.DOTALL)
        for block in code_blocks:
            if "<svg" in block:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message="[DOC-GEN-001-C-01] SVG graphic wrapped inside code block. Embed directly as HTML.",
                        suggestion="Remove backticks enclosing the SVG markup.",
                    )
                )

        # Rule 2: Blank lines inside <svg>
        svg_matches = re.finditer(r"<svg.*?>.*?</svg>", content, re.DOTALL)
        for match in svg_matches:
            svg_content = match.group(0)
            lines = svg_content.splitlines()
            for line_no, line in enumerate(lines, 1):
                if not line.strip():
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=line_no,
                            column=1,
                            message="[DOC-GEN-001-C-01] Blank line found inside <svg> tags.",
                            suggestion="Remove empty line from SVG body.",
                        )
                    )

        return violations
