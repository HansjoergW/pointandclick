"""Rule CDE-PYT-021: UI method decomposition by concern."""

from __future__ import annotations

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

DEFAULT_UI_PATH_FRAGMENTS: tuple[str, ...] = ("presentation/", "pacdesigner/")
DEFAULT_MAX_STATEMENTS = 50
DEFAULT_MAX_BRANCHES = 12


def _count_statements_and_branches(*, func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> tuple[int, int]:
    """Count AST statements and branch nodes inside a function body."""
    statements = 0
    branches = 0
    for node in ast.walk(func_node):
        if node is func_node:
            continue
        if isinstance(node, ast.stmt):
            statements += 1
        if isinstance(
            node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.ExceptHandler)
        ):
            branches += 1
    return statements, branches


class UiMethodDecompositionRule(ASTFileRule):
    """Enforces statement and branch complexity bounds on UI/view methods (CDE-PYT-021)."""

    metadata = RuleMetadata(
        id="CDE-PYT-021",
        title="UI Method Decomposition by Concern",
        description=(
            "UI and view methods must stay decomposed by concern and within statement/branch complexity bounds."
        ),
        category="code",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-PYT-021-C-01",
                description="UI methods do not exceed configured statement or branch complexity limits.",
                check_type="Static",
                reference="UiMethodDecompositionRule",
            ),
        ],
        rationale="Monolithic UI redraw or event handlers degrade readability and trigger Ruff PLR0912/PLR0915.",
        bad_example="def on_draw(self): # 75 statements handling background, entities, and HUD inline",
        good_example="def on_draw(self): self._draw_background(); self._draw_entities(); self._draw_hud()",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python source modules under configured UI path fragments."""
        norm = file_path.as_posix()
        if not norm.endswith(".py") or ("src/" not in norm and not norm.startswith("src/")):
            return False
        raw = self.config.get("ui_path_fragments")
        fragments = tuple(x for x in raw if isinstance(x, str)) if isinstance(raw, list) else DEFAULT_UI_PATH_FRAGMENTS
        return any(frag in norm for frag in fragments)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag UI methods exceeding statement or branch thresholds."""
        raw_stmt = self.config.get("max_statements")
        max_stmt = int(raw_stmt) if isinstance(raw_stmt, int) else DEFAULT_MAX_STATEMENTS
        raw_branch = self.config.get("max_branches")
        max_branch = int(raw_branch) if isinstance(raw_branch, int) else DEFAULT_MAX_BRANCHES

        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            stmt_count, branch_count = _count_statements_and_branches(func_node=node)
            if stmt_count > max_stmt or branch_count > max_branch:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        message=(
                            f"[CDE-PYT-021-C-01] UI method '{node.name}' has {stmt_count} statements "
                            f"and {branch_count} branches (limits: {max_stmt}/{max_branch})."
                        ),
                        suggestion="Decompose per visual layer or interaction concern into focused private helpers.",
                    )
                )
        return violations
