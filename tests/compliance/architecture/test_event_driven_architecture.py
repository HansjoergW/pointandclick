"""Compliance tests for Event-Driven Inter-Subsystem Communication (ARC-LAY-009)."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
REGISTRIES_DIR = PROJECT_ROOT / "src" / "pacframework" / "core" / "registries"

FORBIDDEN_PRESENTATION_METHODS_ON_CONTEXT = {
    "change_scene",
    "trigger_dialog_or_knot",
    "_resolve_audio_path",
}

FORBIDDEN_PRESENTATION_PROPERTIES_ON_CONTEXT = {
    "camera_controller",
    "dialog_ui",
    "scene_section",
}


def _check_context_body(node: ast.ClassDef, py_file: Path, violations: list[str]) -> None:
    for item in node.body:
        if isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef):
            if item.name in FORBIDDEN_PRESENTATION_METHODS_ON_CONTEXT:
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)}: Context protocol '{node.name}' "
                    f"declares forbidden presentation orchestration method '{item.name}'."
                )
            if item.name in FORBIDDEN_PRESENTATION_PROPERTIES_ON_CONTEXT:
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)}: Context protocol '{node.name}' "
                    f"declares forbidden presentation property '{item.name}'."
                )


@pytest.mark.compliance(rule="ARC-LAY-009", check="ARC-LAY-009-C-01")
def test_no_presentation_methods_on_core_contexts() -> None:
    """Verifies that Core action contexts (*Context protocols) do not declare presentation orchestration methods.

    Rule: ARC-LAY-009-C-01
    """
    violations: list[str] = []

    for py_file in REGISTRIES_DIR.glob("*.py"):
        with py_file.open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name.endswith("Context"):
                _check_context_body(node, py_file, violations)

    assert not violations, (
        "ARC-LAY-009-C-01 violation: Presentation methods or properties declared on Core Context protocols:\n"
        + "\n".join(violations)
    )


def _check_call_node(node: ast.Call, py_file: Path, violations: list[str]) -> None:
    if not isinstance(node.func, ast.Attribute):
        return

    if node.func.attr in FORBIDDEN_PRESENTATION_METHODS_ON_CONTEXT:
        violations.append(
            f"{py_file.relative_to(PROJECT_ROOT)} (line {node.lineno}): "
            f"Direct call to forbidden presentation method '{node.func.attr}()'. "
            f"Action handlers must publish request events on event_bus instead."
        )
    if isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "camera_controller":
        violations.append(
            f"{py_file.relative_to(PROJECT_ROOT)} (line {node.lineno}): "
            f"Direct call to camera_controller method '{node.func.attr}()'. "
            f"Action handlers must publish request events on event_bus instead."
        )


@pytest.mark.compliance(rule="ARC-LAY-009", check="ARC-LAY-009-C-02")
def test_registry_handlers_publish_events() -> None:
    """Verifies that registry action handlers in core/registries/ do not invoke presentation methods directly.

    Handlers must publish request events via event_bus.publish(...) rather than invoking
    context.change_scene, context.trigger_dialog_or_knot, or context.camera_controller.* directly.

    Rule: ARC-LAY-009-C-02
    """
    violations: list[str] = []

    for py_file in REGISTRIES_DIR.glob("*.py"):
        with py_file.open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                _check_call_node(node, py_file, violations)

    assert not violations, (
        "ARC-LAY-009-C-02 violation: Direct presentation method calls found in registry handlers:\n"
        + "\n".join(violations)
    )
