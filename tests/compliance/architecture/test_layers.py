"""Compliance tests for architectural layering and module dependency rules."""

import ast
from pathlib import Path

import pytest

# Paths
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


@pytest.mark.compliance("ARC-LAY-001-C-02")
def test_framework_root_cleanliness() -> None:
    """Verifies that framework root contains only engine code, schemas, and tests with no demo game assets."""
    # 1. Verify src/ contains ONLY pacframework
    src_subdirs = [p.name for p in SRC_DIR.iterdir() if p.is_dir() and p.name != "__pycache__"]
    assert src_subdirs == ["pacframework"], (
        f"Framework root src/ must only contain 'pacframework', found: {src_subdirs}"
    )

    # 2. Verify data/ contains ONLY schemas/
    data_dir = PROJECT_ROOT / "data"
    if data_dir.exists():
        data_entries = [p.name for p in data_dir.iterdir() if p.name != "__pycache__"]
        assert set(data_entries).issubset({"schemas", ".gitkeep"}), (
            f"Framework root data/ must only contain 'schemas', found: {data_entries}"
        )

    # 3. Verify root has no dialogue/ or assets/ directories (migrated to demo_game/)
    assert not (PROJECT_ROOT / "dialogue").exists(), "Found root 'dialogue/' directory; must reside in demo_game/"
    assert not (PROJECT_ROOT / "assets").exists(), "Found root 'assets/' directory; must reside in demo_game/"


@pytest.mark.compliance("ARC-LAY-002-C-01")
def test_framework_does_not_import_game() -> None:
    """Verifies that framework code does not import from or reference demo_game or game layer."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        imports = get_imports_from_file(py_file)
        for imp in imports:
            is_game_import = imp in ("game", "demo_game") or imp.startswith(("game.", "demo_game."))
            assert not is_game_import, (
                f"Architecture violation: '{py_file.relative_to(PROJECT_ROOT)}' imports from game layer ('{imp}')"
            )

        with Path(py_file).open(encoding="utf-8") as f:
            content = f.read()
            rel_path = py_file.relative_to(PROJECT_ROOT)
            assert "demo_game" not in content, (
                f"Architecture violation: '{rel_path}' contains literal reference to 'demo_game'"
            )


@pytest.mark.compliance("ARC-LAY-002-C-02")
def test_framework_tests_do_not_reference_demo_game() -> None:
    """Verifies that root tests/ do not import or reference demo_game resources."""
    tests_dir = PROJECT_ROOT / "tests"

    for py_file in tests_dir.rglob("*.py"):
        # Allow compliance meta-tests that specifically check architecture cleanliness or test coverage across projects
        if py_file.name in ("test_layers.py", "test_tasks.py", "test_guideline_coverage.py"):
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            content = f.read()
            rel_path = py_file.relative_to(PROJECT_ROOT)
            assert "demo_game" not in content, (
                f"Architecture violation: Framework test '{rel_path}' contains literal reference to 'demo_game'. "
                "Framework tests must only use synthetic test resources in tests/resources/."
            )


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
                allowed_nav_anim = relative_path.parts[1] == "navigation" and "rendering.animation" in imp
                allowed_scene_renderer = relative_path.parts[1] == "scene" and (
                    "rendering.drawables" in imp or "rendering.entity_sprite_renderer" in imp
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


class HardcodedPathVisitor(ast.NodeVisitor):
    """AST visitor to find hardcoded game paths in non-docstring constants."""

    def __init__(self) -> None:
        self.violations: list[str] = []

    def visit_Module(self, node: ast.Module) -> None:
        self.visit_body(node.body)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        for base in node.bases:
            self.visit(base)
        for kw in node.keywords:
            self.visit(kw)
        self.visit_body(node.body)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        self.visit(node.args)
        if node.returns:
            self.visit(node.returns)
        self.visit_body(node.body)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        for dec in node.decorator_list:
            self.visit(dec)
        self.visit(node.args)
        if node.returns:
            self.visit(node.returns)
        self.visit_body(node.body)

    def visit_body(self, body: list[ast.stmt]) -> None:
        if not body:
            return
        start = 0
        if (
            isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)
        ):
            start = 1
        for stmt in body[start:]:
            self.visit(stmt)

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str):
            val = node.value
            normalized = val.replace("\\", "/")
            parts = normalized.split("/")

            # Check for path components that are exactly 'data' or 'assets'
            has_forbidden_component = any(part in ("data", "assets") for part in parts)

            # Check for specific files or folder structures
            has_forbidden_file = any(pattern in normalized for pattern in ("characters/", "scenes/", "items.json"))

            if has_forbidden_component or has_forbidden_file:
                self.violations.append(val)


@pytest.mark.compliance("ARC-LAY-003-C-01")
def test_framework_has_no_hardcoded_data_paths() -> None:
    """Verifies that framework code does not contain hardcoded paths to game data/resources."""
    pacframework_dir = SRC_DIR / "pacframework"
    violations: list[str] = []

    for py_file in pacframework_dir.rglob("*.py"):
        # Engine config defaults and CLI tooling define standard default output conventions
        if ("core" in py_file.parts and "engine" in py_file.parts) or ("cli" in py_file.parts):
            continue

        with Path(py_file).open(encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read(), filename=str(py_file))
            except SyntaxError:
                continue

        visitor = HardcodedPathVisitor()
        visitor.visit(tree)
        for val in visitor.violations:
            violations.append(f"{py_file.relative_to(PROJECT_ROOT)}: {val!r}")

    assert not violations, "Found hardcoded game resource references in pacframework:\n" + "\n".join(violations)


@pytest.mark.compliance("ARC-LAY-004-C-01")
def test_models_and_entities_have_no_arcade_dependency() -> None:
    """Verifies that Pydantic models (data schemas) and Entity modules do not import arcade."""
    pacframework_dir = SRC_DIR / "pacframework"

    for py_file in pacframework_dir.rglob("*.py"):
        if py_file.name in ("models.py", "drawings.py", "entity.py", "entities.py") or "core" in py_file.parts:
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

    # Valid suffixes by responsibility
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

            # Skip Protocols, Enums or internal private classes
            is_protocol_or_enum = any(
                (isinstance(b, ast.Name) and b.id in ("Protocol", "Enum", "StrEnum", "IntEnum"))
                or (isinstance(b, ast.Attribute) and b.attr in ("Protocol", "Enum", "StrEnum", "IntEnum"))
                for b in node.bases
            )
            if is_protocol_or_enum or cname.endswith("Protocol") or cname.startswith("_"):
                continue

            if layer == "core":
                # Check that core classes end with allowed suffixes or start with CutsceneStep
                is_cutscene_step = cname.startswith("CutsceneStep")
                if not (is_cutscene_step or any(cname.endswith(sfx) or cname == sfx for sfx in valid_core_suffixes)):
                    violations.append(
                        f"{py_file.relative_to(PROJECT_ROOT)}: Class '{cname}' in core layer "
                        "does not end with an allowed semantic suffix "
                        "(e.g. Model, Config, Manager, Controller, Runner, Entity)."
                    )
            elif layer == "rendering":
                is_enum_or_action = cname in ("AnimationAction",)
                if not (
                    is_enum_or_action or any(cname.endswith(sfx) or cname == sfx for sfx in valid_rendering_suffixes)
                ):
                    violations.append(
                        f"{py_file.relative_to(PROJECT_ROOT)}: Class '{cname}' in rendering layer "
                        "does not end with an allowed semantic suffix (e.g. Renderer, Drawable)."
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
        # Allow core/events directory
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
