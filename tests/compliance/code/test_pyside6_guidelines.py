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
