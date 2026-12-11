"""Rule: P-DES-ARC-001 Layer & Package Isolation for Standalone Scene Designer."""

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


class DesignerLayerIsolationRule(ASTFileRule):
    """Enforces that pacframework and demo_game never import pacdesigner."""

    metadata = RuleMetadata(
        id="P-DES-ARC-001",
        title="Standalone Scene Designer Layer & Package Isolation",
        description="The pacdesigner package must remain strictly isolated from pacframework and demo_game.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-DES-ARC-001-C-01",
                description="No file in src/pacframework/ or demo_game/ imports pacdesigner.",
                check_type="Static",
                reference="DesignerLayerIsolationRule",
            ),
            CheckItem(
                id="P-DES-ARC-001-C-02",
                description="No file in src/pacframework/, src/pacdesigner/, or demo_game/ imports paccli.",
                check_type="Static",
                reference="DesignerLayerIsolationRule",
            ),
        ],
        rationale="pacdesigner is developer tooling and must not leak into the headless engine runtime.",
        bad_example="from pacdesigner.canvas import CanvasWidget",
        good_example="from pacframework.core.scene.scene_manager import SceneManager",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacframework, pacdesigner, and demo_game source code."""
        path_str = file_path.as_posix()
        is_framework = "/src/pacframework/" in path_str or path_str.startswith("src/pacframework/")
        is_designer = "/src/pacdesigner/" in path_str or path_str.startswith("src/pacdesigner/")
        is_demo_game = "/demo_game/src/" in path_str or path_str.startswith("demo_game/src/")
        return file_path.suffix == ".py" and (is_framework or is_designer or is_demo_game)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect imports for illegal references to pacdesigner or paccli."""
        path_str = context.file_path.as_posix()
        is_designer = "/src/pacdesigner/" in path_str or path_str.startswith("src/pacdesigner/")
        forbidden_pkgs = ("paccli",) if is_designer else ("pacdesigner", "paccli")

        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if any(alias.name == pkg or alias.name.startswith(f"{pkg}.") for pkg in forbidden_pkgs):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Illegal import of '{alias.name}' inside isolated layer.",
                                severity=self.metadata.default_severity,
                                suggestion="Keep paccli at the top of the dependency hierarchy (ADR-015).",
                            )
                        )
            elif (
                isinstance(node, ast.ImportFrom)
                and node.module
                and any(node.module == pkg or node.module.startswith(f"{pkg}.") for pkg in forbidden_pkgs)
            ):
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"Illegal import from '{node.module}' inside isolated layer.",
                        severity=self.metadata.default_severity,
                        suggestion="Keep paccli at the top of the dependency hierarchy (ADR-015).",
                    )
                )

        return violations
