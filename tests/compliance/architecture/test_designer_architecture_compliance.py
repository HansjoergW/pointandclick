"""Compliance tests for Standalone Scene Designer architecture guidelines (DES-ARC)."""

import ast
import json
from pathlib import Path

import pytest
import yaml

from tests.support.paths import REPO_ROOT

SCENE_MODEL_NAMES = {
    "SceneModel",
    "SceneryModel",
    "WalkboxModel",
    "HotspotModel",
    "EntityModel",
    "DrawingBaseModel",
    "StaticImageDrawingModel",
    "AnimatedSpriteDrawingModel",
}


def _collect_designer_active_files() -> list[Path]:
    """Collects Python source files from active pacdesigner UI packages, excluding deprecated canvas."""
    active_dirs = [
        REPO_ROOT / "src" / "pacdesigner" / "canvaspane",
        REPO_ROOT / "src" / "pacdesigner" / "inspector",
        REPO_ROOT / "src" / "pacdesigner" / "hierarchy",
        REPO_ROOT / "src" / "pacdesigner" / "app",
    ]
    py_files: list[Path] = []
    for d in active_dirs:
        if d.is_dir():
            for p in d.rglob("*.py"):
                py_files.append(p)
    return py_files


def _find_scene_model_mutations(py_file: Path) -> list[str]:
    """Finds direct scene model mutations in a single Python file."""
    violations: list[str] = []
    try:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    except Exception:
        return violations

    for node in ast.walk(tree):
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            targets.extend(node.targets)
        elif isinstance(node, ast.AugAssign):
            targets.append(node.target)

        for target in targets:
            if not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)):
                continue
            name_lower = target.value.id.lower()
            if any(
                candidate in name_lower for candidate in ("scenemodel", "scenerymodel", "walkboxmodel", "hotspotmodel")
            ):
                rel_path = py_file.relative_to(REPO_ROOT).as_posix()
                violations.append(
                    f"{rel_path}:{node.lineno} directly mutates '{target.value.id}.{target.attr}' "
                    f"without routing through DocumentContext or QUndoCommand."
                )
    return violations


class TestDesignerArchitectureCompliance:
    """Test suite verifying DES-ARC rules for pacdesigner."""

    @pytest.mark.compliance("DES-ARC-002-C-01")
    def test_designer_ui_never_mutates_scene_models_directly(self) -> None:
        """Verifies that active UI packages do not directly reassign scene model attributes.

        UI panels, canvas tools, and widgets must not mutate raw scene models directly.
        All mutations must be routed via DocumentContext or QUndoCommand subclasses.
        """
        py_files = _collect_designer_active_files()
        assert py_files, "No active pacdesigner UI files found to inspect."

        violations: list[str] = []
        for py_file in py_files:
            violations.extend(_find_scene_model_mutations(py_file))

        assert not violations, (
            "State decoupling violation (DES-ARC-002)! Direct scene model mutation detected:\n" + "\n".join(violations)
        )

    @pytest.mark.compliance("DES-ARC-003-C-01")
    def test_workspace_scene_yaml_files_validate_against_schema(self) -> None:
        """Validates all scene YAML and JSON files across demo_game and tests against SceneModel schema."""
        from pydantic import ValidationError

        from pacframework.core.scene.models import SceneModel

        scene_dirs = [
            REPO_ROOT / "demo_game" / "assets" / "data" / "scenes",
            REPO_ROOT / "tests" / "fixtures" / "scenes",
        ]

        scene_files: list[Path] = []
        for s_dir in scene_dirs:
            if s_dir.is_dir():
                for ext in ("*.yaml", "*.yml", "*.json"):
                    scene_files.extend(s_dir.rglob(ext))

        assert scene_files, "No scene files found to validate."

        failures: list[str] = []
        for scene_file in scene_files:
            content = scene_file.read_text(encoding="utf-8")
            try:
                data = json.loads(content) if scene_file.suffix == ".json" else yaml.safe_load(content)
            except Exception as e:
                failures.append(f"{scene_file.name}: parse error - {e}")
                continue

            try:
                SceneModel.model_validate(data)
            except ValidationError as err:
                for error in err.errors():
                    loc = ".".join(str(p) for p in error.get("loc", [])) or "<root>"
                    failures.append(f"{scene_file.name} [{loc}]: {error.get('msg')}")

        assert not failures, (
            "Schema compliance violation (DES-ARC-003-C-01)! Scene files failed schema validation:\n"
            + "\n".join(failures)
        )

    @pytest.mark.compliance("DES-ARC-004-C-01", "DES-ARC-004-C-02")
    def test_canvaspane_delegates_layout_math_to_pacframework(self) -> None:
        """Verifies that canvaspane projection and elements delegate layout math to pacframework.rendering.layout."""
        projection_dir = REPO_ROOT / "src" / "pacdesigner" / "canvaspane" / "projection"
        elements_dir = REPO_ROOT / "src" / "pacdesigner" / "canvaspane" / "elements"

        assert projection_dir.is_dir(), f"Missing projection directory: {projection_dir}"
        assert elements_dir.is_dir(), f"Missing elements directory: {elements_dir}"

        # Verify that drawable_projection.py imports the canonical layout functions
        drawable_proj_file = projection_dir / "drawable_projection.py"
        assert drawable_proj_file.is_file(), f"Missing file: {drawable_proj_file}"

        tree = ast.parse(drawable_proj_file.read_text(encoding="utf-8"), filename=str(drawable_proj_file))
        layout_imports: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "pacframework.rendering.layout":
                layout_imports.extend(alias.name for alias in node.names)

        required_layout_funcs = {"calculate_drawbox_rect", "project_bottom_left_to_top_left"}
        missing = required_layout_funcs - set(layout_imports)
        assert not missing, (
            f"Layout reuse violation (DES-ARC-004)! drawable_projection.py must import {required_layout_funcs}. "
            f"Missing: {missing}"
        )
