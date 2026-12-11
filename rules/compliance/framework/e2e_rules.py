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

    - P-CDE-FW-E2E-001: Driver facade exclusivity (no direct arcade imports or low-level view dispatch).
    - P-CDE-FW-E2E-002: Deterministic frame stepping (no direct view.on_update or raw time.sleep() calls).
    - P-CDE-FW-E2E-003: Mandatory driver.step(...) announcements and @pytest.mark.e2e / @pytest.mark.usecase markers.
    - P-CDE-FW-E2E-004: Synthetic fixture isolation (no demo_game/ or localtools/ paths; headless default, optional --game-headed --slowmo).
    """

    metadata = RuleMetadata(
        id="P-CDE-FW-E2E-001",
        title="Framework End-to-End Testing Guidelines",
        description=(
            "Framework E2E tests under tests/functional/e2e/pacframework/ must interact exclusively via "
            "three-actor driver facades (GameplayAppDriver, BootstrapAppDriver, CliAppDriver), use "
            "deterministic frame stepping (no time.sleep() or view.on_update), announce steps via "
            "driver.step(...), carry @pytest.mark.e2e and @pytest.mark.usecase markers, and isolate "
            "synthetic fixtures (no demo_game/ or localtools/ paths; headless by default with optional "
            "--game-headed --slowmo)."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-FW-E2E-001-C-01",
                description="Framework E2E tests do not directly import arcade or bypass drivers to scene_section/mouse handlers.",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
            CheckItem(
                id="P-CDE-FW-E2E-002-C-01",
                description="Framework E2E tests step simulation via driver.advance_frames/advance_until (no view.on_update or time.sleep()).",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
            CheckItem(
                id="P-CDE-FW-E2E-003-C-01",
                description="Framework E2E test functions announce driver.step(...) and carry @pytest.mark.e2e and @pytest.mark.usecase markers.",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
            CheckItem(
                id="P-CDE-FW-E2E-004-C-01",
                description="Framework E2E tests do not reference demo_game/ or localtools/ paths (use synthetic sandbox; headless default, --game-headed --slowmo optional).",
                check_type="Static",
                reference="FrameworkE2ETestingRule",
            ),
        ],
        rationale=(
            "Keeps framework E2E tests hermetic, decoupled from Arcade window lifecycles, and deterministic "
            "across headless CI and interactive --game-headed --slowmo observation."
        ),
        bad_example="import arcade\nimport time\ntime.sleep(0.5)\nview.scene_section.on_mouse_press(x, y, 1, 0)\nview.on_update(2.0)",
        good_example=(
            '@pytest.mark.e2e\n@pytest.mark.usecase("UC-FW-001")\n'
            'def test_walk(gameplay_driver):\n    gameplay_driver.step("Step 1: Click hotspot")\n'
            '    gameplay_driver.click_hotspot(hotspot_id="npc_character")\n'
            "    gameplay_driver.advance_until(predicate=lambda d: d.is_dialog_active)"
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
        violations.extend(self._check_forbidden_calls_and_attrs(context=context))
        violations.extend(self._check_test_functions(context=context))
        violations.extend(self._check_synthetic_asset_isolation(context=context))
        return violations

    def _check_forbidden_imports(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct arcade imports in framework E2E test modules."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in FORBIDDEN_FRAMEWORK_E2E_IMPORTS:
                        violations.append(
                            Violation(
                                rule_id="P-CDE-FW-E2E-001",
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"[P-CDE-FW-E2E-001-C-01] Direct import of '{alias.name}' is forbidden in framework E2E tests.",
                                severity=Severity.ERROR,
                                suggestion="Interact with the runtime exclusively via GameplayAppDriver or BootstrapAppDriver.",
                            )
                        )
            elif isinstance(node, ast.ImportFrom):
                if (node.module or "").split(".")[0] in FORBIDDEN_FRAMEWORK_E2E_IMPORTS:
                    violations.append(
                        Violation(
                            rule_id="P-CDE-FW-E2E-001",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"[P-CDE-FW-E2E-001-C-01] Direct import from '{node.module}' is forbidden in framework E2E tests.",
                            severity=Severity.ERROR,
                            suggestion="Interact with the runtime exclusively via GameplayAppDriver or BootstrapAppDriver.",
                        )
                    )
        return violations

    def _check_forbidden_calls_and_attrs(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct view.on_update, internal view input attributes, and raw time.sleep()."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "sleep"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "time"
            ):
                violations.append(
                    Violation(
                        rule_id="P-CDE-FW-E2E-002",
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message="[P-CDE-FW-E2E-002-C-01] Raw time.sleep() is forbidden in framework E2E tests.",
                        severity=Severity.ERROR,
                        suggestion="Use driver.advance_frames(...), driver.advance_until(...), or --slowmo pacing.",
                    )
                )
                continue

            if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_INTERNAL_ATTRIBUTES:
                is_update = node.attr == "on_update"
                rule_id = "P-CDE-FW-E2E-002" if is_update else "P-CDE-FW-E2E-001"
                check_id = "P-CDE-FW-E2E-002-C-01" if is_update else "P-CDE-FW-E2E-001-C-01"
                suggestion = (
                    "Use driver.advance_frames(...) or driver.advance_until(...) for deterministic frame stepping."
                    if is_update
                    else "Use GameplayAppDriver user-intent methods (click_world, click_hotspot) instead of internal view hooks."
                )
                violations.append(
                    Violation(
                        rule_id=rule_id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"[{check_id}] Direct access to internal runtime attribute '{node.attr}' is forbidden.",
                        severity=Severity.ERROR,
                        suggestion=suggestion,
                    )
                )
        return violations

    def _check_test_functions(self, *, context: ASTContext) -> list[Violation]:
        """Verify driver.step(...) announcements and @pytest.mark.e2e / @pytest.mark.usecase markers."""
        violations: list[Violation] = []
        for node in context.tree.body:
            if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
                continue

            has_step = any(
                isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "step"
                for sub in ast.walk(node)
            )
            if not has_step:
                violations.append(
                    Violation(
                        rule_id="P-CDE-FW-E2E-003",
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"[P-CDE-FW-E2E-003-C-01] Framework E2E test '{node.name}' has no driver.step(...) announcements.",
                        severity=Severity.ERROR,
                        suggestion="Announce each scenario step via driver.step('Step X: ...').",
                    )
                )

            decorator_names: set[str] = set()
            for dec in node.decorator_list:
                if isinstance(dec, ast.Attribute):
                    decorator_names.add(dec.attr)
                elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                    decorator_names.add(dec.func.attr)

            if "e2e" not in decorator_names:
                violations.append(
                    Violation(
                        rule_id="P-CDE-FW-E2E-003",
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"[P-CDE-FW-E2E-003-C-01] Framework E2E test '{node.name}' is missing @pytest.mark.e2e marker.",
                        severity=Severity.ERROR,
                        suggestion="Add @pytest.mark.e2e decorator.",
                    )
                )
            if "usecase" not in decorator_names:
                violations.append(
                    Violation(
                        rule_id="P-CDE-FW-E2E-003",
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=f"[P-CDE-FW-E2E-003-C-01] Framework E2E test '{node.name}' is missing @pytest.mark.usecase marker.",
                        severity=Severity.ERROR,
                        suggestion="Add @pytest.mark.usecase('UC-FW-XXX') decorator.",
                    )
                )
        return violations

    def _check_synthetic_asset_isolation(self, *, context: ASTContext) -> list[Violation]:
        """Flag any string literal referencing demo_game or localtools asset paths."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                norm = node.value.replace("\\", "/")
                if "demo_game" in norm or "localtools" in norm:
                    violations.append(
                        Violation(
                            rule_id="P-CDE-FW-E2E-004",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"[P-CDE-FW-E2E-004-C-01] External asset reference '{node.value}' is forbidden in framework E2E tests.",
                            severity=Severity.ERROR,
                            suggestion="Use synthetic assets cloned via create_synthetic_game_sandbox in tmp_path.",
                        )
                    )
        return violations
