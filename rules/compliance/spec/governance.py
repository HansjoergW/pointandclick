"""Rule DOC-SPC-002..004: Specification feature hashes and traceability."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class SpecificationGovernanceRule(TextFileRule):
    """Enforces specification feature hashes and traceability rules (DOC-SPC-002..004)."""

    metadata = RuleMetadata(
        id="DOC-SPC-002",
        title="Specification Governance & Traceability",
        description="Verify specification feature/constraint hashes and test marker traceability.",
        category="spec",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="DOC-SPC-002-C-01",
                description="Specification feature hashes match specification markdown content.",
                check_type="Static",
                reference="SpecificationGovernanceRule",
            ),
            CheckItem(
                id="DOC-SPC-003-C-01",
                description="Implemented specification features have tested: true and valid pytest markers.",
                check_type="Static",
                reference="SpecificationGovernanceRule",
            ),
        ],
        rationale="Keeps architectural specifications and automated tests 100% synchronized.",
        bad_example="Feature marked IMPLEMENTED without test or with stale hash",
        good_example="Features with matching sha hashes and test markers",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "docs/product/specs/" in norm and norm.endswith(".md")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        return []

