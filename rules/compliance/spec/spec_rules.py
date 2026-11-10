"""Rules: Context Specification Document Governance (DOC-SPC-001)."""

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

ALLOWED_SPEC_DOMAINS = {"dsn", "fw", "game"}


class SpecificationDocumentRule(TextFileRule):
    """Enforces placement, uppercase ContextID naming, and frontmatter on specification files."""

    metadata = RuleMetadata(
        id="DOC-SPC-001",
        title="Specification Document Location, Structure, and Domain Separation",
        description="Specifications must reside under docs/product/specs/<domain>/<CONTEXT_ID>.md and carry matching frontmatter.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-SPC-001-C-01",
                description="Specification files reside in flat allowed domain subfolders (dsn, fw, game) with uppercase stem.",
                check_type="Static",
                reference="SpecificationDocumentRule",
            ),
            CheckItem(
                id="DOC-SPC-001-C-02",
                description="Specification frontmatter matches SPEC-<CONTEXT_ID> and context_id matches uppercase stem.",
                check_type="Static",
                reference="SpecificationDocumentRule",
            ),
        ],
        rationale="Guarantees strict domain separation and predictable machine referencing of specifications.",
        bad_example="docs/product/specs/my_spec.md",
        good_example="docs/product/specs/dsn/DSN-CANVAS.md with id: SPEC-DSN-CANVAS",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to .md files under docs/product/specs/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".md"
            and ("docs/product/specs/" in path_str or path_str.startswith("docs/product/specs/"))
            and file_path.name != "README.md"
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Validate location, uppercase filename stem, and frontmatter."""
        violations: list[Violation] = []
        path = context.file_path
        parts = path.parts

        try:
            specs_idx = parts.index("specs")
            rel_parts = parts[specs_idx + 1 :]
        except ValueError:
            return violations

        if len(rel_parts) != 2:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=path,
                    line=1,
                    column=1,
                    message=f"Specification file must be directly under docs/product/specs/<domain>/, found nested: {path}",
                    severity=Severity.ERROR,
                )
            )
            return violations

        domain = rel_parts[0]
        if domain not in ALLOWED_SPEC_DOMAINS:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=path,
                    line=1,
                    column=1,
                    message=f"Domain folder '{domain}' is not in allowed spec domains: {sorted(ALLOWED_SPEC_DOMAINS)}",
                    severity=Severity.ERROR,
                )
            )

        stem = path.stem
        if not stem.isupper():
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=path,
                    line=1,
                    column=1,
                    message=f"Specification filename '{path.name}' must be entirely uppercase matching ContextID.",
                    severity=Severity.ERROR,
                )
            )

        match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", context.content, re.DOTALL)
        if not match:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=path,
                    line=1,
                    column=1,
                    message="Missing YAML frontmatter in specification document.",
                    severity=Severity.ERROR,
                )
            )
            return violations

        raw_yaml = match.group(1)
        frontmatter: dict[str, str] = {}
        for line in raw_yaml.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                frontmatter[k.strip()] = v.strip().strip("'\"")

        expected_id = f"SPEC-{stem}"
        if frontmatter.get("id") != expected_id:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=path,
                    line=1,
                    column=1,
                    message=f"Frontmatter 'id' must be '{expected_id}', got '{frontmatter.get('id')}'.",
                    severity=Severity.ERROR,
                )
            )

        return violations

