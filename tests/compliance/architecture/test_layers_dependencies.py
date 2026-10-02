"""Compliance tests for framework layer dependencies and structure (ARC-LAY-004, 005, 006, 007, 008, 010, 015)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"


def get_imports_from_file(file_path: Path) -> list[str]:
    """Statically parse a Python file and return all imported module names."""
    imports: list[str] = []
    with Path(file_path).open(encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=str(file_path))
        except SyntaxError:
            return []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)

    return imports


@pytest.mark.compliance("ARC-LAY-005-C-01")
def test_framework_internal_dependencies() -> None:
    """Verifies dependency directions within the framework layers."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        relative_path = py_file.relative_to(pacframework_dir)
        module_parts = relative_path.parts

        if not module_parts:
            continue

        # Check for core package boundaries
        is_core = "core" in module_parts
        imports = get_imports_from_file(py_file)

        for imp in imports:
            if is_core:
                # Rule ARC-LAY-005: core must not import rendering/presentation (except protocols & drawables)
                is_nav = len(module_parts) > 1 and module_parts[1] == "navigation"
                allowed_nav_anim = is_nav and "rendering.animation" in imp
                allowed_scene_renderer = (
                    len(module_parts) > 1
                    and module_parts[1] == "scene"
                    and ("rendering.drawables" in imp or "rendering.entity_sprite_renderer" in imp)
                )
                if not (allowed_nav_anim or allowed_scene_renderer):
                    assert "rendering" not in imp, (
                        f"Architecture violation: core file '{relative_path}' "
                        f"is not allowed to import from rendering: '{imp}'"
                    )
                    assert "presentation" not in imp, (
                        f"Architecture violation: core file '{relative_path}' "
                        f"is not allowed to import from presentation: '{imp}'"
                    )

            if imp.startswith("pacframework."):
                parts = imp.split(".")
                # Check narrative story runner constraint: pure ink runner must not depend on concrete scene manager
                if relative_path.name == "ink_runner.py":
                    assert not any(x in parts for x in ("scene", "rendering", "presentation")), (
                        f"Architecture violation: narrative component '{py_file.name}' is not allowed to import '{imp}'"
                    )


@pytest.mark.compliance("ARC-LAY-004-C-01")
def test_models_and_entities_have_no_arcade_dependency() -> None:
    """Verifies that Pydantic models (data schemas) and Entity modules do not import arcade."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        if py_file.name in ("models.py", "drawings.py", "entity.py", "entities.py"):
            imports = get_imports_from_file(py_file)
            for imp in imports:
                is_arcade_import = imp == "arcade" or imp.startswith("arcade.")
                assert not is_arcade_import, (
                    f"Architecture violation in '{py_file.relative_to(PROJECT_ROOT)}': "
                    f"Pure data models and core entities must not import rendering libraries like '{imp}'."
                )


@pytest.mark.compliance("ARC-LAY-004-C-02")
def _check_drawable_draw_calls(node: ast.ClassDef, py_file_name: str) -> None:
    for item in node.body:
        if not (isinstance(item, ast.FunctionDef) and item.name == "draw"):
            continue
        for sub_node in ast.walk(item):
            if not isinstance(sub_node, ast.Call):
                continue
            func = sub_node.func
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "arcade"
                and func.attr.startswith("draw_")
            ):
                raise AssertionError(
                    f"Architecture violation: '{node.name}.draw()' in '{py_file_name}' directly "
                    f"calls 'arcade.{func.attr}'. Drawables must delegate to stateless Renderers."
                )


def _validate_drawable_class(node: ast.ClassDef, py_file_name: str) -> None:
    method_names = {item.name for item in node.body if isinstance(item, ast.FunctionDef)}
    assert "draw" in method_names, f"Drawable '{node.name}' in '{py_file_name}' missing 'draw()' method."
    assert "get_ground_pivot" in method_names, (
        f"Drawable '{node.name}' in '{py_file_name}' missing 'get_ground_pivot()' method."
    )
    _check_drawable_draw_calls(node, py_file_name)


def test_drawables_implement_protocol_and_delegate_rendering() -> None:
    """Verifies that concrete Drawables implement the protocol and delegate to Renderers without direct draw calls."""
    drawables_dir = SRC_DIR / "pacframework" / "rendering" / "drawables"

    for py_file in drawables_dir.glob("*.py"):
        if py_file.name in ("__init__.py", "base.py"):
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=str(py_file))

        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.endswith("Drawable"):
                _validate_drawable_class(node, py_file.name)


@pytest.mark.compliance("ARC-LAY-006-C-01")
def test_no_monolithic_root_models_or_config() -> None:
    """Verifies that no monolithic models.py or config.py exists at the root of pacframework/core."""
    core_dir = SRC_DIR / "pacframework" / "core"

    assert not (core_dir / "config.py").exists(), (
        "Architecture violation: Monolithic 'src/pacframework/core/config.py' must not exist. "
        "Use modular package 'src/pacframework/core/engine/' instead."
    )
    assert not (core_dir / "config").exists(), (
        "Architecture violation: Vague 'src/pacframework/core/config/' package must not exist. "
        "Use specific 'src/pacframework/core/engine/' package instead."
    )
    assert not (core_dir / "json" / "models.py").exists(), (
        "Architecture violation: Monolithic 'src/pacframework/core/json/models.py' must not exist. "
        "Place Pydantic models in their respective subsystem packages (e.g. core/scene/models.py)."
    )


@pytest.mark.compliance("ARC-LAY-007-C-01")
@pytest.mark.compliance("ARC-LAY-007-C-02")
@pytest.mark.compliance("ARC-LAY-007-C-03")
def test_class_naming_conventions() -> None:
    """Verifies semantic class naming suffixes across all framework subsystems."""
    pacframework_dir = SRC_DIR / "pacframework"
    violations: list[str] = []

    valid_core_suffixes = (
        "Model",
        "Config",
        "Manager",
        "Controller",
        "Runner",
        "Entity",
        "Driver",
        "Error",
        "Exception",
        "Point",
        "Dimension",
        "Polygon",
        "BoundingBox",
        "Registry",
        "Registration",
        "Binding",
        "Updatable",
        "Drawable",
        "Loader",
        "Info",
        "Manifest",
        "Context",
        "Bus",
        "Event",
    )
    valid_rendering_suffixes = (
        "Renderer",
        "Drawable",
        "Model",
        "Config",
        "Sheet",
        "Provider",
        "SpriteSheet",
        "LPCSpriteSheet",
        "Registration",
    )

    for py_file in pacframework_dir.rglob("*.py"):
        if py_file.name == "__init__.py":
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        rel_parts = py_file.relative_to(pacframework_dir).parts
        layer = rel_parts[0]

        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            cname = node.name

            is_protocol_or_enum = any(
                (isinstance(b, ast.Name) and b.id in ("Protocol", "Enum", "StrEnum", "IntEnum"))
                or (isinstance(b, ast.Attribute) and b.attr in ("Protocol", "Enum", "StrEnum", "IntEnum"))
                for b in node.bases
            )
            if is_protocol_or_enum or cname.endswith("Protocol") or cname.startswith("_"):
                continue

            if layer == "core":
                is_cutscene_step = cname.startswith("CutsceneStep")
                if not (is_cutscene_step or any(cname.endswith(sfx) or cname == sfx for sfx in valid_core_suffixes)):
                    violations.append(
                        f"{py_file.relative_to(PROJECT_ROOT)}: Class '{cname}' in core layer "
                        "does not end with an allowed semantic suffix."
                    )
            elif layer == "rendering":
                is_enum_or_action = cname in ("AnimationAction",)
                if not (
                    is_enum_or_action or any(cname.endswith(sfx) or cname == sfx for sfx in valid_rendering_suffixes)
                ):
                    violations.append(
                        f"{py_file.relative_to(PROJECT_ROOT)}: Class '{cname}' in rendering layer "
                        "does not end with an allowed semantic suffix."
                    )

    assert not violations, "Class naming violations found in pacframework:\n" + "\n".join(violations)


@pytest.mark.compliance("ARC-LAY-008-C-01")
def test_no_internal_imports_from_cli() -> None:
    """Verifies that core, presentation, rendering, and testing do not import from pacframework.cli."""
    pacframework_dir = SRC_DIR / "pacframework"
    internal_layers = ["core", "presentation", "rendering", "testing"]

    for layer_name in internal_layers:
        layer_dir = pacframework_dir / layer_name
        if not layer_dir.is_dir():
            continue

        for py_file in layer_dir.rglob("*.py"):
            imports = get_imports_from_file(py_file)
            for imp in imports:
                is_cli_import = imp == "pacframework.cli" or imp.startswith("pacframework.cli.")
                assert not is_cli_import, (
                    f"Architecture violation: Internal module '{py_file.relative_to(PROJECT_ROOT)}' "
                    f"is not allowed to import from CLI interface layer: '{imp}'"
                )


@pytest.mark.compliance("ARC-LAY-010-C-01")
def test_events_reside_exclusively_in_core_events() -> None:
    """Verifies that all framework *Event classes reside strictly under src/pacframework/core/events/."""
    pacframework_dir = SRC_DIR / "pacframework"
    core_events_dir = pacframework_dir / "core" / "events"
    violations: list[str] = []

    for py_file in pacframework_dir.rglob("*.py"):
        if core_events_dir in py_file.parents or py_file.parent == core_events_dir:
            continue

        with py_file.open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name.endswith("Event") and node.name != "EventBus":
                violations.append(
                    f"{py_file.relative_to(PROJECT_ROOT)}: Class '{node.name}' violates ARC-LAY-010-C-01. "
                    f"All framework event classes must be defined strictly in 'src/pacframework/core/events/'."
                )

    assert not violations, "Event classes defined outside core/events/:\n" + "\n".join(violations)


@pytest.mark.compliance("ARC-LAY-015-C-01")
def test_editor_layer_isolation() -> None:
    """Verifies that no framework package (outside cli) and no game project imports from pacframework.editor."""
    pacframework_dir = SRC_DIR / "pacframework"
    demo_game_dir = PROJECT_ROOT / "demo_game" / "src"

    forbidden_framework_layers = ["core", "presentation", "rendering", "testing"]
    directories_to_check: list[Path] = [pacframework_dir / layer for layer in forbidden_framework_layers]
    if demo_game_dir.is_dir():
        directories_to_check.append(demo_game_dir)

    violations: list[str] = []

    for base_dir in directories_to_check:
        if not base_dir.is_dir():
            continue
        for py_file in base_dir.rglob("*.py"):
            imports = get_imports_from_file(py_file)
            for imp in imports:
                if imp == "pacframework.editor" or imp.startswith("pacframework.editor."):
                    violations.append(
                        f"{py_file.relative_to(PROJECT_ROOT)}: Forbidden import '{imp}' "
                        "violates ARC-LAY-015-C-01 (Editor subsystem must remain isolated from runtime)."
                    )

    assert not violations, "Forbidden pacframework.editor imports detected:\n" + "\n".join(violations)
