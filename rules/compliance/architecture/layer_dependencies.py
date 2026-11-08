"""Rule: ARC-LAY-005 Strict Layer Dependency Flow in pacframework."""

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

DEFAULT_ALLOWED_DEPENDENCIES: dict[str, list[str]] = {
    "pacframework.core": ["pacframework.exceptions"],
    "pacframework.presentation": ["pacframework.core", "pacframework.exceptions"],
    "pacframework.cli": ["pacframework.core", "pacframework.presentation", "pacframework.exceptions"],
}


class FrameworkLayerDependenciesRule(ASTFileRule):
    """Enforces downward-only layer dependencies inside src/pacframework/."""

    metadata = RuleMetadata(
        id="ARC-LAY-005",
        title="Strict Layer Dependency Flow",
        description="Core layer cannot import Presentation or CLI; Presentation cannot import CLI.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="ARC-LAY-005-C-01",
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

    def _determine_layer(self, *, file_path: Path) -> str | None:
        """Extract layer prefix (e.g. 'pacframework.core') from file path."""
        path_str = file_path.as_posix()
        if "pacframework/core/" in path_str:
            return "pacframework.core"
        if "pacframework/presentation/" in path_str:
            return "pacframework.presentation"
        if "pacframework/cli/" in path_str:
            return "pacframework.cli"
        return None

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect imports against allowed layer dependencies."""
        current_layer = self._determine_layer(file_path=context.file_path)
        if current_layer is None:
            return []

        allowed = self.config.get("allowed_dependencies", DEFAULT_ALLOWED_DEPENDENCIES).get(current_layer, [])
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
                parts = imported_module.split(".")
                if len(parts) >= 2:
                    target_layer = f"{parts[0]}.{parts[1]}"
                    if target_layer != current_layer and target_layer not in allowed:
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Illegal import '{imported_module}' in {current_layer}. Allowed: {allowed}",
                                severity=self.metadata.default_severity,
                                suggestion="Invert dependency using event bus, callbacks, or move to higher layer.",
                            )
                        )

        return violations
