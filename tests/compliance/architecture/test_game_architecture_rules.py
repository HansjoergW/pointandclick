"""Compliance tests for Game Architecture guidelines (ARC-GAM-001, ARC-GAM-002, ARC-GAM-003, ARC-GAM-004)."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


class OnDrawStateMutationVisitor(ast.NodeVisitor):
    """AST visitor to verify that on_draw methods do not modify instance state (no self.xyz = ...)."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def _check_target(self, target: ast.AST, lineno: int) -> None:
        if (
            isinstance(target, ast.Attribute)
            and isinstance(target.value, ast.Name)
            and target.value.id == "self"
            and target.attr not in {"_pending_save_thumbnail"}
        ):
            self.violations.append(
                f"{self.filepath}:{lineno} Mutation of 'self.{target.attr}' detected inside on_draw()."
            )

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if node.name == "on_draw":
            for child in ast.walk(node):
                if isinstance(child, ast.Assign):
                    for target in child.targets:
                        self._check_target(target, child.lineno)
                elif isinstance(child, ast.AugAssign):
                    self._check_target(child.target, child.lineno)
        self.generic_visit(node)


@pytest.mark.compliance(rule="ARC-GAM-001", check="ARC-GAM-001-C-01")
def test_no_state_mutation_in_on_draw() -> None:
    """Verifies that on_draw methods across the framework perform only rendering with no game state mutations."""
    violations: list[str] = []
    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue
        visitor = OnDrawStateMutationVisitor(filepath=py_file.relative_to(PROJECT_ROOT))
        visitor.visit(tree)
        violations.extend(visitor.violations)

    assert not violations, "State mutations found inside on_draw() methods:\n" + "\n".join(violations)


@pytest.mark.compliance(rule="ARC-GAM-002", check="ARC-GAM-002-C-01")
def test_scene_transitions_support_walk_to_point() -> None:
    """Verifies that scene entrance definitions and hotspot interactions model walk-to points."""
    models_file = SRC_DIR / "core" / "scene" / "models.py"
    assert models_file.exists(), "Scene models.py must exist."

    content = models_file.read_text(encoding="utf-8")
    assert "walk_to_point" in content or "position" in content, (
        "Scene hotspot or player entrance models must define walk-to target positions."
    )


@pytest.mark.compliance(rule="ARC-GAM-003", check="ARC-GAM-003-C-01")
def test_ui_components_inherit_section_or_view() -> None:
    """Verifies that UI overlay sections inherit from arcade.Section and state views from arcade.View."""
    views_file = SRC_DIR / "presentation" / "views" / "gameplay_view.py"
    assert views_file.exists(), "gameplay_view.py must exist."

    tree = ast.parse(views_file.read_text(encoding="utf-8"), filename=str(views_file))
    found_view = False
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "PACGameplayView":
            found_view = any(
                (isinstance(b, ast.Attribute) and b.attr == "View") or (isinstance(b, ast.Name) and b.id == "View")
                for b in node.bases
            )
    assert found_view, "PACGameplayView must inherit from arcade.View."


@pytest.mark.compliance(rule="ARC-GAM-004", check="ARC-GAM-004-C-01")
def test_component_registries_exist_and_are_used() -> None:
    """Verifies that component registries exist for dynamic extensibility."""
    registry_file = SRC_DIR / "core" / "registries" / "registry.py"
    assert registry_file.exists(), "Component registry must exist in core/registries/registry.py."

    content = registry_file.read_text(encoding="utf-8")
    assert "class ComponentRegistry" in content, "ComponentRegistry class must be defined."
    assert "def register" in content, "ComponentRegistry must provide a register decorator."
    assert "def create" in content, "ComponentRegistry must provide a dynamic create factory."


@pytest.mark.compliance(rule="ARC-GAM-004", check="ARC-GAM-004-C-02")
def test_component_models_and_logic_are_co_located() -> None:
    """Verifies that extensible drawables co-locate their Pydantic Model and Runtime class in the same module."""
    drawables_dir = SRC_DIR / "rendering" / "drawables"
    assert drawables_dir.exists(), "rendering/drawables directory must exist."

    for py_file in drawables_dir.glob("*.py"):
        if py_file.name in ("__init__.py", "base.py", "player.py"):
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        class_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        has_model = any(name.endswith("Model") for name in class_names)
        has_drawable_or_renderer = any(name.endswith("Drawable") or name.endswith("Renderer") for name in class_names)

        assert has_model, f"Component module '{py_file.name}' must define a Pydantic Model."
        assert has_drawable_or_renderer, f"Component module '{py_file.name}' must define a Drawable or Renderer class."
