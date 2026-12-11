"""Rules: Context Specification Document Governance (P-DOC-SPC-001)."""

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
from tools.ase_compliance.governance.spec.drift import _extract_feature_description
from tools.ase_compliance.governance.spec.hasher import compute_spec_hash

ALLOWED_SPEC_DOMAINS = {"dsn", "fw", "game"}


class SpecificationDocumentRule(TextFileRule):
    """Enforces placement, uppercase ContextID naming, and frontmatter on specification files."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-001",
        title="Specification Document Location, Structure, and Domain Separation",
        description="Specifications must reside under docs/product/specs/<domain>/<CONTEXT_ID>.md and carry matching frontmatter.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-001-C-01",
                description="Specification files reside in flat allowed domain subfolders (dsn, fw, game) with uppercase stem.",
                check_type="Static",
                reference="SpecificationDocumentRule",
            ),
            CheckItem(
                id="P-DOC-SPC-001-C-02",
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


class SpecHashIntegrityRule(TextFileRule):
    """Enforces that every Feature block in a spec document has a valid, up-to-date Hash."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-003",
        title="Specification Feature Hash Presence and Integrity",
        description="Every Feature block in a specification document must have a non-pending Hash matching its text.",
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-003-C-01",
                description="Feature block defines a non-pending Hash field.",
                check_type="Static",
                reference="SpecHashIntegrityRule",
            ),
            CheckItem(
                id="P-DOC-SPC-003-C-02",
                description="Recorded Feature Hash matches compute_spec_hash of the Feature description.",
                check_type="Static",
                reference="SpecHashIntegrityRule",
            ),
        ],
        rationale="Prevents unhashed or stale specification entries from silently bypassing drift detection.",
        bad_example="- **Hash:** `pending`",
        good_example="- **Hash:** `a1b2c`",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to .md files under docs/product/specs/ (excluding README.md)."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".md"
            and ("docs/product/specs/" in path_str or path_str.startswith("docs/product/specs/"))
            and file_path.name != "README.md"
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Validate that every Feature block has a non-pending Hash matching its description."""
        violations: list[Violation] = []
        content = context.content
        feature_re = re.compile(r"^###\s+(F-[A-Z0-9-]+)\b", re.MULTILINE)
        hash_re = re.compile(r"-\s+\*\*Hash:\*\*\s*`?([A-Za-z0-9_-]+)`?", re.IGNORECASE)

        matches = list(feature_re.finditer(content))
        for idx, match in enumerate(matches):
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
            block = content[match.start() : end]
            feature_id = match.group(1)
            line_num = content[: match.start()].count("\n") + 1

            hash_match = hash_re.search(block)
            if not hash_match:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_num,
                        column=1,
                        message=f"Feature '{feature_id}' is missing a Hash field.",
                        severity=self.metadata.default_severity,
                    )
                )
                continue

            recorded_hash = hash_match.group(1)
            desc = _extract_feature_description(feature_block=block)
            expected_hash = compute_spec_hash(text=desc)
            if recorded_hash.lower() != expected_hash.lower():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_num,
                        column=1,
                        message=(
                            f"Feature '{feature_id}' hash mismatch: "
                            f"recorded '{recorded_hash}' != computed '{expected_hash}'."
                        ),
                        severity=self.metadata.default_severity,
                    )
                )

        constraint_row_re = re.compile(
            r"^\|\s*`?(F-[A-Z0-9-]+-C-\d+)`?\s*\|\s*(.*?)\s*\|\s*[^|]+\|\s*[^|]+\|\s*`?([A-Za-z0-9_-]+)`?\s*\|",
            re.MULTILINE,
        )
        for c_match in constraint_row_re.finditer(content):
            constraint_id = c_match.group(1)
            desc = c_match.group(2).strip()
            recorded_hash = c_match.group(3).strip()
            expected_hash = compute_spec_hash(text=desc)
            if recorded_hash.lower() != expected_hash.lower():
                line_num = content[: c_match.start()].count("\n") + 1
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_num,
                        column=1,
                        message=(
                            f"Constraint '{constraint_id}' hash mismatch: "
                            f"recorded '{recorded_hash}' != computed '{expected_hash}'."
                        ),
                        severity=self.metadata.default_severity,
                    )
                )

        return violations


class SpecFeatureDescriptionRule(TextFileRule):
    """Enforces that every Feature block uses a non-empty plain prose description."""

    metadata = RuleMetadata(
        id="P-DOC-SPC-004",
        title="Specification Feature Plain Prose Description",
        description=(
            "Every Feature block must provide a non-empty plain prose description below its metadata bullets "
            "and must not use a '- **Description:**' metadata bullet."
        ),
        category="docs",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DOC-SPC-004-C-01",
                description="Feature block does not use a '- **Description:**' metadata bullet.",
                check_type="Static",
                reference="SpecFeatureDescriptionRule",
            ),
            CheckItem(
                id="P-DOC-SPC-004-C-02",
                description="Feature block has a non-empty plain prose description.",
                check_type="Static",
                reference="SpecFeatureDescriptionRule",
            ),
        ],
        rationale="Ensures consistent feature formatting and prevents empty-string hashes (e3b0c).",
        bad_example="- **Description:** Some feature description.",
        good_example="Some feature description.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to .md files under docs/product/specs/ (excluding README.md)."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".md"
            and ("docs/product/specs/" in path_str or path_str.startswith("docs/product/specs/"))
            and file_path.name != "README.md"
        )

    def check_text(self, *, context: FileContext) -> list[Violation]:
        """Validate that every Feature block has a non-empty plain prose description."""
        violations: list[Violation] = []
        content = context.content
        feature_re = re.compile(r"^###\s+(F-[A-Z0-9-]+)\b", re.MULTILINE)
        desc_bullet_re = re.compile(r"^-\s+\*\*Description:\*\*", re.MULTILINE | re.IGNORECASE)

        matches = list(feature_re.finditer(content))
        for idx, match in enumerate(matches):
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
            block = content[match.start() : end]
            feature_id = match.group(1)
            line_num = content[: match.start()].count("\n") + 1

            if desc_bullet_re.search(block):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_num,
                        column=1,
                        message=(
                            f"Feature '{feature_id}' uses a '- **Description:**' bullet; "
                            "use a plain prose paragraph below the metadata bullets instead."
                        ),
                        severity=self.metadata.default_severity,
                    )
                )
                continue

            if not _extract_feature_description(feature_block=block).strip():
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_num,
                        column=1,
                        message=f"Feature '{feature_id}' is missing a plain prose description.",
                        severity=self.metadata.default_severity,
                    )
                )

        return violations

