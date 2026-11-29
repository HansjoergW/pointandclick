"""Rules: Framework End-to-End Testing Guidelines (CDE-FW-E2E)."""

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

FORBIDDEN_FRAMEWORK_E2E_IMPORTS = frozenset({"arcade"})
FORBIDDEN_INTERNAL_ATTRIBUTES = frozenset({"scene_section", "on_update", "on_mouse_press", "on_mouse_release"})


class FrameworkE2ETestingRule(ASTFileRule):
    """Enforces pacframework E2E testing discipline under tests/functional/e2e/pacframework/:

    - CDE-FW-E2E-001: Driver facade exclusivity (no direct arcade imports or low-level view dispatch).
    - CDE-FW-E2E-002: Deterministic frame stepping (no direct view.on_update calls in test bodies).
    """

    metadata = RuleMetadata(
        id="CDE-FW-E2E-001",
        title="Framework End-to-End Testing Guidelines",
        description=(
            "Framework E2E tests under tests/functional/e2e/pacframework/ must interact exclusively via "
            "three-actor driver facades (GameplayAppDriver, BootstrapAppDriver, CliAppDriver) using "
            "deterministic frame stepping without direct Arcade window or internal view calls."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-FW-E2E-001-C-01",
                description="Framework E2E tests do not directly import arcade or bypass drivers to scene_section.",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
            CheckItem(
                id="CDE-FW-E2E-002-C-01",
                description="Framework E2E tests step simulation via driver.advance_frames/advance_until, not view.on_update.",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
        ],
        rationale=(
            "Keeps framework E2E tests decoupled from Arcade window lifecycles, guarantees viewport/camera "
            "coordinate fidelity, and ensures deterministic frame-stepped execution in headless and headed modes."
        ),
        bad_example="import arcade\nview.scene_section.on_mouse_press(x, y, 1, 0)\nview.on_update(2.0)",
        good_example=(
            'gameplay_driver.step("Step 1: Click hotspot")\n'
            'gameplay_driver.click_hotspot(hotspot_id="npc_character")\n'
            "gameplay_driver.advance_until(predicate=lambda d: d.is_dialog_active)"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Apply only to test_*.py files under tests/functional/e2e/pacframework/."""
        path_str = file_path.as_posix()
        return (
            file_path.suffix == ".py"
            and file_path.name.startswith("test_")
            and (
                "tests/functional/e2e/pacframework/" in path_str
                or path_str.startswith("tests/functional/e2e/pacframework/")
            )
        )

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect pacframework E2E test files against CDE-FW-E2E rules."""
        violations: list[Violation] = []
        violations.extend(self._check_forbidden_imports(context=context))
        violations.extend(self._check_forbidden_internal_calls(context=context))
        return violations

    def _check_forbidden_imports(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct arcade imports in framework E2E test modules."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_pkg = alias.name.split(".")[0]
                    if root_pkg in FORBIDDEN_FRAMEWORK_E2E_IMPORTS:
                        violations.append(
                            Violation(
                                rule_id="CDE-FW-E2E-001",
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Direct import of '{alias.name}' is forbidden in framework E2E tests.",
                                severity=Severity.ERROR,
                                suggestion="Interact with the runtime exclusively via GameplayAppDriver or BootstrapAppDriver.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom):
                root_pkg = (node.module or "").split(".")[0]
                if root_pkg in FORBIDDEN_FRAMEWORK_E2E_IMPORTS:
                    violations.append(
                        Violation(
                            rule_id="CDE-FW-E2E-001",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Direct import from '{node.module}' is forbidden in framework E2E tests.",
                            severity=Severity.ERROR,
                            suggestion="Interact with the runtime exclusively via GameplayAppDriver or BootstrapAppDriver.",
                        )
                    )
        return violations

    def _check_forbidden_internal_calls(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct calls to view.on_update or low-level input/scene_section internals."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Attribute):
                continue
            if node.attr not in FORBIDDEN_INTERNAL_ATTRIBUTES:
                continue
            rule_id = "CDE-FW-E2E-002" if node.attr == "on_update" else "CDE-FW-E2E-001"
            suggestion = (
                "Use driver.advance_frames(...) or driver.advance_until(...) for deterministic frame stepping."
                if node.attr == "on_update"
                else "Use GameplayAppDriver user-intent methods (click_world, click_hotspot) instead of internal view hooks."
            )
            violations.append(
                Violation(
                    rule_id=rule_id,
                    file_path=context.file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=f"Direct access to internal runtime attribute '{node.attr}' is forbidden in framework E2E tests.",
                    severity=Severity.ERROR,
                    suggestion=suggestion,
                )
            )
        return violations
