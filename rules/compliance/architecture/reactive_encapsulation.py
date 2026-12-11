"""Project-specific compliance rule verifying reactive encapsulation & EventBus boundaries (P-ARC-LAY-011)."""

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

COORDINATOR_MUTATION_METHODS: dict[str, set[str]] = {
    "SceneTransitionCoordinator": {"change_scene"},
    "SaveLoadCoordinator": {"save_game", "load_game", "open_save_dialog", "open_load_dialog"},
    "NarrativeCoordinator": {"trigger_dialog_or_knot"},
}

COORDINATOR_ATTRIBUTE_NAMES: set[str] = {
    "scene_coordinator",
    "save_load_coordinator",
    "narrative_coordinator",
}


class ReactiveEncapsulationRule(ASTFileRule):
    """Enforces reactive encapsulation: coordinators must not have mutation methods invoked directly (P-ARC-LAY-011)."""

    metadata = RuleMetadata(
        id="P-ARC-LAY-011",
        title="Reactive Encapsulation and EventBus Boundary",
        description="State mutations on coordinators must strictly be triggered via EventBus events, never direct method calls.",
        category="architecture",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-ARC-LAY-011-C-01",
                description="Zero direct mutation calls on coordinator instances in src/pacframework/.",
                check_type="Static",
                reference="ReactiveEncapsulationRule",
            )
        ],
        rationale="Calling coordinator mutations directly bypasses EventBus audit trails and breaks decoupled state transitions.",
        bad_example="context.scene_coordinator.change_scene('intro')",
        good_example="event_bus.publish(SceneChangeEvent(target_scene_id='intro'))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacframework source files outside coordinators themselves."""
        path_str = file_path.as_posix()
        if ".venv" in path_str or "site-packages" in path_str:
            return False
        if "/coordinators/" in path_str:
            return False
        return file_path.suffix == ".py" and ("/src/pacframework/" in path_str or path_str.startswith("src/pacframework/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check AST for forbidden direct coordinator mutation calls."""
        violations: list[Violation] = []

        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue

            method_name = node.func.attr
            target_node = node.func.value

            if isinstance(target_node, ast.Attribute) and target_node.attr in COORDINATOR_ATTRIBUTE_NAMES:
                for _cls_name, mutation_methods in COORDINATOR_MUTATION_METHODS.items():
                    if method_name in mutation_methods:
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset + 1,
                                message=f"Direct coordinator mutation call '{target_node.attr}.{method_name}()' detected.",
                                severity=self.metadata.default_severity,
                                suggestion="Publish an event via EventBus (e.g. event_bus.publish(...)) instead of calling mutation methods directly.",
                            )
                        )

        return violations

