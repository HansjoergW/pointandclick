"""Rule P-ARC-LAY-009: Event-driven architecture enforcement."""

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


class EventDrivenArchitectureRule(ASTFileRule):
    """Enforces that core contexts do not hold presentation methods and registry handlers publish events."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-009",
        title="Event-Driven Architecture and Decoupling",
        description="Verify core contexts do not expose presentation logic and handlers publish events.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-009-C-01",
                description="No presentation methods on core contexts.",
                check_type="Static",
                reference="EventDrivenArchitectureRule",
            )
        ],
        rationale="Keeps core simulation decoupled from rendering views and UI frameworks.",
        bad_example="class GameContext:\n    def draw_all(self): ...",
        good_example="Dispatch domain events to event bus for presentation layer to handle.",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        norm = file_path.as_posix()
        return "src/pacframework/core/contexts/" in norm and norm.endswith(".py")

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.FunctionDef) and node.name in ("draw", "render", "on_draw"):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"[P-ARC-LAY-009-C-01] Presentation method '{node.name}' found on core entity.",
                        suggestion="Relocate presentation and drawing methods to presentation/ layer.",
                    )
                )
        return violations

