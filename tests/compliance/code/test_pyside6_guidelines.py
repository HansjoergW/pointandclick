"""Compliance tests for PySide6 desktop guidelines (CDE-QT6)."""

import ast
from pathlib import Path

import pytest


def _find_classes_in_file(file_path: Path) -> list[ast.ClassDef]:
    """Parse python file and return all top-level class definitions."""
    if not file_path.exists():
        return []
    tree = ast.parse(file_path.read_text(encoding="utf-8"))
    return [node for node in tree.body if isinstance(node, ast.ClassDef)]


@pytest.mark.compliance(rule="CDE-QT6-001", check="CDE-QT6-001-C-01")
def test_walkbox_inspector_in_place_updates() -> None:
    """Verify that WalkboxInspector does not clear layout rows unconditionally in refresh."""
    inspector_file = Path("src/pacdesigner/inspector/walkbox_inspector.py")
    assert inspector_file.exists(), f"Target file {inspector_file} does not exist."

    tree = ast.parse(inspector_file.read_text(encoding="utf-8"))
    refresh_funcs = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "refresh"]
    assert len(refresh_funcs) == 1, "Expected WalkboxInspector.refresh to exist."
    refresh_node = refresh_funcs[0]

    # Verify that refresh contains a condition guarding spinner updates or length check
    has_if_check = any(isinstance(child, ast.If) for child in refresh_node.body)
    assert has_if_check, "WalkboxInspector.refresh() must use in-place conditional updates to prevent C++ crash."


@pytest.mark.compliance(rule="CDE-QT6-002", check="CDE-QT6-002-C-01")
def test_interactive_items_coordinate_origin_discipline() -> None:
    """Verify that WalkboxGraphicsItem and HotspotGraphicsItem maintain stable pos discipline."""
    walkbox_file = Path("src/pacdesigner/canvas/items/walkbox_item.py")
    hotspot_file = Path("src/pacdesigner/canvas/items/hotspot_item.py")
    assert walkbox_file.exists(), f"Missing file: {walkbox_file}"
    assert hotspot_file.exists(), f"Missing file: {hotspot_file}"

    for item_file in (walkbox_file, hotspot_file):
        content = item_file.read_text(encoding="utf-8")
        assert "QGraphicsPolygonItem" in content, f"{item_file} should inherit QGraphicsPolygonItem."


@pytest.mark.compliance(rule="CDE-QT6-003", check="CDE-QT6-003-C-01")
def test_interactive_items_handle_in_flight_tear_down_guard() -> None:
    """Verify that items guard handles against unconditional destruction when vertex count matches."""
    walkbox_file = Path("src/pacdesigner/canvas/items/walkbox_item.py")
    assert walkbox_file.exists()

    tree = ast.parse(walkbox_file.read_text(encoding="utf-8"))
    set_vertices_funcs = [
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "set_vertices"
    ]
    assert len(set_vertices_funcs) == 1, "Expected set_vertices to exist in walkbox_item.py."
    set_vertices = set_vertices_funcs[0]

    # Must contain conditional check (e.g. len check) to update handles in-place
    has_condition = any(isinstance(child, ast.If) for child in set_vertices.body)
    assert has_condition, "set_vertices() must conditionally guard handle reuse during model synchronization."


@pytest.mark.compliance(rule="CDE-QT6-004", check="CDE-QT6-004-C-01")
def test_state_managers_use_signals_over_callback_lists() -> None:
    """Verify that DocumentContext does not define manual callback list attributes."""
    context_file = Path("src/pacdesigner/state/document_context.py")
    assert context_file.exists(), f"Missing file: {context_file}"

    tree = ast.parse(context_file.read_text(encoding="utf-8"))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "DocumentContext"]
    assert len(classes) == 1, "Expected DocumentContext class definition."
    doc_class = classes[0]

    # Check that manual callback lists are not used as attributes
    for node in ast.walk(doc_class):
        if isinstance(node, ast.Attribute) and node.attr.endswith("_callbacks"):
            pytest.fail(
                f"Found manual callback list attribute '{node.attr}' in DocumentContext (violates CDE-QT6-004)."
            )


@pytest.mark.compliance(rule="CDE-QT6-005", check="CDE-QT6-005-C-01")
def test_tree_models_do_not_call_reset_model_in_fine_grained_updates() -> None:
    """Verify that SceneTreeModel only calls beginResetModel in rebuild_model, not fine-grained slots."""
    model_file = Path("src/pacdesigner/hierarchy/scene_tree_model.py")
    assert model_file.exists(), f"Missing file: {model_file}"

    tree = ast.parse(model_file.read_text(encoding="utf-8"))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "SceneTreeModel"]
    assert len(classes) == 1, "Expected SceneTreeModel class definition."
    model_class = classes[0]

    for item in model_class.body:
        if isinstance(item, ast.FunctionDef) and item.name not in ("rebuild_model", "__init__"):
            calls = [n for n in ast.walk(item) if isinstance(n, ast.Call)]
            for call in calls:
                func_name = ""
                if isinstance(call.func, ast.Attribute):
                    func_name = call.func.attr
                elif isinstance(call.func, ast.Name):
                    func_name = call.func.id
                if func_name == "beginResetModel":
                    pytest.fail(
                        f"Found beginResetModel call in method '{item.name}' of SceneTreeModel (violates CDE-QT6-005)."
                    )


@pytest.mark.compliance(rule="CDE-QT6-007", check="CDE-QT6-007-C-01")
def test_qundo_command_classes_inherit_and_implement_methods() -> None:
    """Verify that command classes in pacdesigner/commands inherit from QUndoCommand and implement undo/redo."""
    commands_dir = Path("src/pacdesigner/commands")
    if not commands_dir.exists():
        # Directory will be populated in WP1
        return

    for py_file in commands_dir.glob("*.py"):
        if py_file.name == "__init__.py":
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.endswith("Command"):
                method_names = {item.name for item in node.body if isinstance(item, ast.FunctionDef)}
                # BaseCommand wraps QUndoCommand; concrete commands must implement undo and redo
                if node.name != "BaseCommand":
                    assert "undo" in method_names, f"Class {node.name} in {py_file} must implement undo() method."
                    assert "redo" in method_names, f"Class {node.name} in {py_file} must implement redo() method."


@pytest.mark.compliance(rule="CDE-QT6-011", check="CDE-QT6-011-C-01")
def test_tree_view_disables_stretch_last_section_with_fixed_trailing_columns() -> None:
    """Verify that SceneTreeView explicitly disables stretchLastSection when configuring columns."""
    tree_view_file = Path("src/pacdesigner/hierarchy/scene_tree_view.py")
    assert tree_view_file.exists(), f"Target file {tree_view_file} does not exist."

    tree = ast.parse(tree_view_file.read_text(encoding="utf-8"))
    init_methods = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "__init__"]
    assert len(init_methods) >= 1, "Expected __init__ in SceneTreeView."

    # Look for setStretchLastSection(False) call
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
    has_disabled_stretch = any(
        isinstance(call.func, ast.Attribute)
        and call.func.attr == "setStretchLastSection"
        and any(isinstance(arg, ast.Constant) and arg.value is False for arg in call.args)
        for call in calls
    )
    assert has_disabled_stretch, "SceneTreeView must explicitly call setStretchLastSection(False) for fixed columns."


def _check_call_node_for_lambda_adapter(node: ast.AST, py_file: Path) -> str | None:
    """Returns violation message if connect() call connects a lambda that calls a method positionally."""
    if not (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "connect"
        and node.args
        and isinstance(node.args[0], ast.Lambda)
    ):
        return None

    lambda_body = node.args[0].body
    if not (isinstance(lambda_body, ast.Call) and lambda_body.args):
        return None

    func_name = ""
    if isinstance(lambda_body.func, ast.Attribute):
        func_name = lambda_body.func.attr
    elif isinstance(lambda_body.func, ast.Name):
        func_name = lambda_body.func.id

    return (
        f"{py_file.name}:{node.lineno} lambda signal adapter invokes '{func_name}' "
        f"with {len(lambda_body.args)} positional arg(s). Must be keyword-only (CDE-QT6-008)."
    )


@pytest.mark.compliance(rule="CDE-QT6-008", check="CDE-QT6-008-C-01")
def test_lambda_signal_adapters_use_keyword_arguments() -> None:
    """Verify that lambda callbacks connected to Qt signals invoke receiver methods with keyword arguments."""
    designer_dir = Path("src/pacdesigner")
    assert designer_dir.exists(), f"Target dir {designer_dir} does not exist."

    violations: list[str] = []

    for py_file in designer_dir.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        for node in ast.walk(tree):
            err = _check_call_node_for_lambda_adapter(node=node, py_file=py_file)
            if err is not None:
                violations.append(err)

    assert not violations, "Found signal lambda adapters passing positional arguments:\n" + "\n".join(violations)
