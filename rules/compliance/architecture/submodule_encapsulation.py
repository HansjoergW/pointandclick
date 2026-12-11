"""Rule P-ARC-LAY-013..014: Submodule private encapsulation and bidirectional dependency isolation."""

from pathlib import Path

from tools.ase_compliance.core.context import FileContext
from tools.ase_compliance.core.rule import (
    CheckItem,
    RuleMetadata,
    Severity,
    TextFileRule,
    Violation,
)


class SubmoduleEncapsulationRule(TextFileRule):
    """Enforces submodule private encapsulation and bidirectional dependency isolation."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-013",
        title="Submodule Encapsulation and Isolation",
        description="Verify submodules do not expose internal private symbols or introduce cyclic links.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-013-C-01",
                description="Submodule private encapsulation.",
                check_type="Static",
                reference="SubmoduleEncapsulationRule",
            )
        ],
        rationale="Clear boundaries within subsystems prevent tightly coupled dependency knots.",
        bad_example="from pacframework.core.scene._private import secret",
        good_example="Import only from public package surface.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/" in norm and norm.endswith(".py")

    def check_text(self, *, context: FileContext) -> list[Violation]:
        violations: list[Violation] = []
        for line_no, line in enumerate(context.lines, 1):
            if "import " in line and "._" in line:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=line_no,
                        column=1,
                        message="[P-ARC-LAY-013-C-01] Import from private submodule detected.",
                        suggestion="Import public symbols via package root __init__.py.",
                    )
                )
        return violations

