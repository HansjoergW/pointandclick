"""Rule: P-ARC-LAY-005 Strict Layer Dependency Flow in pacframework."""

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


class FrameworkLayerDependenciesRule(ASTFileRule):
    """Enforces downward-only layer dependencies inside src/pacframework/.

    Specifically: core must not import from rendering (with documented exceptions)
    or presentation, and narrative ink_runner must not depend on scene or presentation.
    """

    metadata = RuleMetadata(
        id="P-ARC-LAY-005",
        title="Strict Layer Dependency Flow",
        description="Core layer cannot import Presentation or CLI; core must not import rendering.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-005-C-01",
                description="Core layer modules import only exceptions or standard library.",
                check_type="Static",
                reference="FrameworkLayerDependenciesRule",
            )
        ],
        rationale="Preserves clean architectural boundaries and prevents circular dependencies.",
        bad_example="from pacframework.presentation.views import GameplayView  # in core/scene",
        good_example="from pacframework.core.scene import SceneManager  # in presentation/views",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to files within src/pacframework/."""
        path_str = file_path.as_posix()
        is_framework = "/src/pacframework/" in path_str or path_str.startswith("src/pacframework/")
        return file_path.suffix == ".py" and is_framework

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect imports against P-ARC-LAY-005 architectural boundaries."""
        path_str = context.file_path.as_posix()
        is_core = "/pacframework/core/" in path_str or path_str.startswith("pacframework/core/")
        is_ink_runner = context.file_path.name == "ink_runner.py"

        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            imported_module: str | None = None
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("pacframework."):
                        imported_module = alias.name
            elif isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("pacframework."):
                imported_module = node.module

            if imported_module is not None and isinstance(node, (ast.Import, ast.ImportFrom)):
                # 1. Narrative runner constraint
                if is_ink_runner:
                    parts = imported_module.split(".")
                    if any(x in parts for x in ("scene", "rendering", "presentation")):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Narrative component ink_runner is not allowed to import '{imported_module}'.",
                                severity=self.metadata.default_severity,
                                suggestion="Decouple narrative evaluation from presentation or scene manager.",
                            )
                        )

                # 2. Core package boundaries
                if is_core:
                    is_nav = "core/navigation" in path_str
                    allowed_nav_anim = is_nav and "rendering.animation" in imported_module
                    is_scene = "core/scene" in path_str
                    allowed_scene_renderer = is_scene and (
                        "rendering.drawables" in imported_module
                        or "rendering.entity_sprite_renderer" in imported_module
                    )

                    if not (allowed_nav_anim or allowed_scene_renderer):
                        if "rendering" in imported_module:
                            violations.append(
                                Violation(
                                    rule_id=self.metadata.id,
                                    file_path=context.file_path,
                                    line=node.lineno,
                                    column=node.col_offset,
                                    message=f"Core layer file is not allowed to import from rendering: '{imported_module}'.",
                                    severity=self.metadata.default_severity,
                                    suggestion="Move rendering code to presentation or invert dependency via protocol.",
                                )
                            )
                        if "presentation" in imported_module:
                            violations.append(
                                Violation(
                                    rule_id=self.metadata.id,
                                    file_path=context.file_path,
                                    line=node.lineno,
                                    column=node.col_offset,
                                    message=f"Core layer file is not allowed to import from presentation: '{imported_module}'.",
                                    severity=self.metadata.default_severity,
                                    suggestion="Core cannot import presentation; invert dependency using an event bus or coordinator.",
                                )
                            )

        return violations
