"""Project-specific compliance rule verifying framework layer boundaries and game isolation (P-ARC-LAY-002)."""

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


class FrameworkGameIsolationRule(ASTFileRule):
    """Enforces that framework engine code does not import or reference demo_game (P-ARC-LAY-002)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-002",
        title="Framework and Game Layer Isolation",
        description="Framework engine code under src/pacframework/ must never import from or reference demo_game.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-002-C-01",
                description="Zero imports or literal references to 'demo_game' in src/pacframework/.",
                check_type="Static",
                reference="FrameworkGameIsolationRule",
            )
        ],
        rationale="The framework engine must remain reusable and 100% agnostic to any specific game implementation.",
        bad_example="from demo_game.src.game import main",
        good_example="# Framework operates exclusively on abstract configurations and injected interfaces",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source files in src/pacframework/."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/pacframework/" in path_str or path_str.startswith("src/pacframework/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden imports from demo_game."""
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            imported = ""
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in ("game", "demo_game") or alias.name.startswith(("game.", "demo_game.")):
                        imported = alias.name
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module in ("game", "demo_game") or node.module.startswith(("game.", "demo_game.")):
                    imported = node.module

            if imported:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=f"Architecture violation: Framework imports from game layer ('{imported}').",
                        severity=self.metadata.default_severity,
                        suggestion="Remove game import. Invert dependency via configuration or dependency injection.",
                    )
                )

        # Check for literal 'demo_game' in source strings (excluding comments)
        if "demo_game" in context.content:
            for node in ast.walk(context.tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and "demo_game" in node.value:
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset + 1,
                            message="Architecture violation: Literal reference to 'demo_game' in framework code.",
                            severity=self.metadata.default_severity,
                            suggestion="Avoid hardcoded 'demo_game' paths. Accept paths via configuration.",
                        )
                    )

        return violations

