"""Compliance tests for Reactive Encapsulation of Event-Consuming Components (ARC-LAY-011)."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src" / "pacframework"
COORDINATORS_DIR = SRC_DIR / "presentation" / "coordinators"

# Mutation methods that must not be called from outside the coordinator itself
COORDINATOR_MUTATION_METHODS: dict[str, set[str]] = {
    "SceneTransitionCoordinator": {"change_scene"},
    "SaveLoadCoordinator": {"save_game", "load_game", "open_save_dialog", "open_load_dialog"},
    "NarrativeCoordinator": {"trigger_dialog_or_knot"},
}

# Attribute names pointing to coordinators on context / view objects
COORDINATOR_ATTRIBUTE_NAMES = {
    "scene_coordinator",
    "save_load_coordinator",
    "narrative_coordinator",
}


def _check_no_direct_mutation_call(node: ast.Call, py_file: Path, violations: list[str]) -> None:
    if not isinstance(node.func, ast.Attribute):
        return

    method_name = node.func.attr
    target_node = node.func.value

    # Match obj.scene_coordinator.change_scene(...) or context.save_load_coordinator.save_game(...)
    if isinstance(target_node, ast.Attribute) and target_node.attr in COORDINATOR_ATTRIBUTE_NAMES:
        for _coord_cls, mutation_methods in COORDINATOR_MUTATION_METHODS.items():
            if method_name in mutation_methods:
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)} (line {node.lineno}): "
                    f"Direct mutation call '{target_node.attr}.{method_name}()'. "
                    f"State mutations must strictly be triggered via event_bus.publish()."
                )


@pytest.mark.compliance(rule="ARC-LAY-011", check="ARC-LAY-011-C-01")
def test_no_direct_mutation_calls_on_coordinators() -> None:
    """Verifies that no production class under src/pacframework/ directly calls mutation methods on coordinators.

    Rule: ARC-LAY-011-C-01
    """
    violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        # Coordinators calling their own methods internally or defining methods is allowed
        with py_file.open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                _check_no_direct_mutation_call(node, py_file, violations)

    assert not violations, (
        "ARC-LAY-011-C-01 violation: Direct mutation calls found on coordinator instances:\n" + "\n".join(violations)
    )


def _check_no_event_bus_bypass(node: ast.If, py_file: Path, violations: list[str]) -> None:
    # Look for patterns like:
    # if self.event_bus is None: ...
    # if self.event_bus is not None: ... else: direct_call()
    test_node = node.test

    # Pattern: if self.event_bus is not None: ... else: ...
    if isinstance(test_node, ast.Compare) and len(test_node.ops) == 1:
        left = test_node.left
        op = test_node.ops[0]
        right = test_node.comparators[0]

        is_event_bus_attr = isinstance(left, ast.Attribute) and left.attr == "event_bus"
        is_none = isinstance(right, ast.Constant) and right.value is None

        if is_event_bus_attr and is_none:
            # If there's an 'else' branch when testing 'is not None', it's a fallback bypass
            if isinstance(op, ast.IsNot) and node.orelse:
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)} (line {node.lineno}): "
                    f"Coordinator contains fallback 'else' branch bypassing event_bus."
                )
            # If testing 'is None' and executing bypass calls in body
            elif isinstance(op, ast.Is) and node.body:
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)} (line {node.lineno}): "
                    f"Coordinator contains defensive 'if self.event_bus is None:' fallback branch."
                )


@pytest.mark.compliance(rule="ARC-LAY-011", check="ARC-LAY-011-C-02")
def test_no_event_bus_bypass_fallbacks_in_coordinators() -> None:
    """Verifies that coordinators do not contain legacy fallback branches bypassing the event_bus.

    Rule: ARC-LAY-011-C-02
    """
    violations: list[str] = []

    for py_file in COORDINATORS_DIR.glob("*.py"):
        with py_file.open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.If):
                _check_no_event_bus_bypass(node, py_file, violations)

    assert not violations, (
        "ARC-LAY-011-C-02 violation: Legacy event_bus bypass fallbacks found in coordinators:\n" + "\n".join(violations)
    )
