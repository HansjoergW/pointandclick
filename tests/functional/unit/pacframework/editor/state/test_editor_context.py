"""Unit tests for pacframework.editor.state.editor_context."""

from pathlib import Path

import pytest

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.editor.state.editor_context import EditorContext, ElementType


def test_editor_context_create_new() -> None:
    """Verifies initializing EditorContext via create_new."""
    context = EditorContext.create_new(scene_id="ctx_scene")
    assert context.scene.id == "ctx_scene"
    assert context.is_dirty is True
    assert context.selection.element_type == ElementType.NONE


def test_editor_context_selection() -> None:
    """Verifies selection manipulation on context."""
    context = EditorContext.create_new(scene_id="ctx_scene")
    context.select(element_type=ElementType.WALKBOX_VERTEX, sub_index=2)
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    assert context.selection.sub_index == 2

    context.clear_selection()
    assert context.selection.element_type == ElementType.NONE
    assert context.selection.sub_index is None


def test_editor_context_walkbox_vertex_manipulation() -> None:
    """Verifies moving, inserting, and deleting walkbox vertices."""
    context = EditorContext.create_new(scene_id="ctx_scene")
    context.clear_dirty()
    assert context.is_dirty is False

    # Move vertex 0
    context.move_walkbox_vertex(index=0, new_point=Point(x=120, y=60))
    assert context.scene.player.walkbox.vertices[0] == Point(x=120, y=60)
    assert context.is_dirty is True

    # Insert vertex
    initial_count = len(context.scene.player.walkbox.vertices)
    context.insert_walkbox_vertex(after_index=0, point=Point(x=300, y=60))
    assert len(context.scene.player.walkbox.vertices) == initial_count + 1
    assert context.scene.player.walkbox.vertices[1] == Point(x=300, y=60)
    assert context.selection.element_type == ElementType.WALKBOX_VERTEX
    assert context.selection.sub_index == 1

    # Remove vertex
    success = context.remove_walkbox_vertex(index=1)
    assert success is True
    assert len(context.scene.player.walkbox.vertices) == initial_count

    # Try removing until minimum of 3
    context.remove_walkbox_vertex(index=0)  # down to 3
    assert len(context.scene.player.walkbox.vertices) == 3
    # Removing when only 3 remain must fail to preserve polygon validity
    assert context.remove_walkbox_vertex(index=0) is False
    assert len(context.scene.player.walkbox.vertices) == 3


def test_editor_context_hotspot_vertex_manipulation() -> None:
    """Verifies modifying hotspot polygon vertices via context."""
    context = EditorContext.create_new(scene_id="ctx_scene")
    hotspot = HotspotModel(
        id="door",
        name="Door",
        polygon=Polygon(
            vertices=[
                Point(x=10, y=10),
                Point(x=50, y=10),
                Point(x=50, y=100),
                Point(x=10, y=100),
            ]
        ),
        actions={"look": "Look at door", "use": "Open door"},
    )
    context.scene.hotspots.append(hotspot)
    context.clear_dirty()

    assert context.get_hotspot_by_id(hotspot_id="door") is not None
    assert context.get_hotspot_by_id(hotspot_id="nonexistent") is None

    context.move_hotspot_vertex(hotspot_id="door", vertex_index=0, new_point=Point(x=15, y=15))
    updated_hs = context.get_hotspot_by_id(hotspot_id="door")
    assert updated_hs is not None
    assert updated_hs.polygon is not None
    assert updated_hs.polygon.vertices[0] == Point(x=15, y=15)
    assert context.is_dirty is True


def test_editor_context_save(tmp_path: Path) -> None:
    """Verifies saving context to disk."""
    save_path = tmp_path / "scene.yaml"
    context = EditorContext.create_new(scene_id="save_ctx", file_path=save_path)
    assert context.is_dirty is True

    context.save()
    assert context.is_dirty is False
    assert save_path.is_file()

    # Verify error when saving without path
    no_path_ctx = EditorContext.create_new(scene_id="no_path")
    with pytest.raises(ValueError, match="Cannot save scene without an assigned file path"):
        no_path_ctx.save()
