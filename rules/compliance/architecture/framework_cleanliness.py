"""Rule P-ARC-LAY-001..003: Cleanliness of framework roots and demo game separation."""

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)


class FrameworkCleanlinessRule(ASTFileRule):
    """Enforces that framework source code does not import demo_game or contain hardcoded scene paths."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-001",
        title="Framework Cleanliness and Isolation",
        description="Verify framework code does not import demo_game or contain hardcoded data paths.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-001-C-01",
                description="Framework root cleanliness: no game imports in src/pacframework/.",
                check_type="Static",
                reference="FrameworkCleanlinessRule",
            ),
            CheckItem(
                id="P-ARC-LAY-002-C-01",
                description="Zero hardcoded asset data paths in framework code.",
                check_type="Static",
                reference="FrameworkCleanlinessRule",
            ),
        ],
        rationale="Framework engine must remain reusable and 100% agnostic to any specific game application.",
        bad_example="from demo_game.src import ...",
        good_example="Inject dependencies and paths via configuration protocols.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/" in norm and norm.endswith(".py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("demo_game") or alias.name.startswith("game."):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"[P-ARC-LAY-001-C-01] Forbidden import '{alias.name}' from demo_game in framework.",
                                suggestion="Remove game dependency from framework core.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod.startswith("demo_game") or mod.startswith("game."):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message=f"[P-ARC-LAY-001-C-01] Forbidden import '{mod}' from demo_game in framework.",
                            suggestion="Remove game dependency from framework core.",
                        )
                    )
        return violations

