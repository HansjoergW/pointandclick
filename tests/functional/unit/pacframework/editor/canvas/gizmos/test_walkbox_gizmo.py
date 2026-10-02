"""Unit tests for pacframework.editor.canvas.gizmos.walkbox_gizmo."""

from pacframework.editor.canvas.gizmos.walkbox_gizmo import WalkboxGizmo
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.editor_context import EditorContext, ElementType


def test_walkbox_gizmo_hit_test_vertex() -> None:
    """Verifies that clicking near a vertex selects the vertex handle."""
    context = EditorContext.create_new(scene_id="gizmo_test")
    # Vertices are: (100, 50), (700, 50), (700, 150), (100, 150)
    cam = EditorCamera()
    gizmo = WalkboxGizmo(handle_radius_pixels=8.0)

    # Hit vertex 0 at (100, 50)
    hit = gizmo.hit_test(world_x=102.0, world_y=51.0, camera=cam, context=context)
    assert hit is not None
    assert hit.element_type == ElementType.WALKBOX_VERTEX
    assert hit.sub_index == 0


def test_walkbox_gizmo_hit_test_interior() -> None:
    """Verifies that clicking inside the polygon selects the walkbox body."""
    context = EditorContext.create_new(scene_id="gizmo_test")
    cam = EditorCamera()
    gizmo = WalkboxGizmo()

    # Hit center of polygon (400, 100)
    hit = gizmo.hit_test(world_x=400.0, world_y=100.0, camera=cam, context=context)
    assert hit is not None
    assert hit.element_type == ElementType.WALKBOX_VERTEX
    assert hit.sub_index is None


def test_walkbox_gizmo_miss() -> None:
    """Verifies that clicking outside the polygon returns None."""
    context = EditorContext.create_new(scene_id="gizmo_test")
    cam = EditorCamera()
    gizmo = WalkboxGizmo()

    hit = gizmo.hit_test(world_x=50.0, world_y=10.0, camera=cam, context=context)
    assert hit is None


def test_walkbox_gizmo_draw() -> None:
    """Verifies drawing walkbox polygon, lines, and handles."""
    from unittest.mock import patch

    context = EditorContext.create_new(scene_id="gizmo_test")
    cam = EditorCamera()
    gizmo = WalkboxGizmo()

    with (
        patch("arcade.draw_polygon_filled") as mock_poly,
        patch("arcade.draw_line") as mock_line,
        patch("arcade.draw_circle_filled") as mock_circle,
        patch("arcade.draw_circle_outline") as mock_outline,
    ):
        gizmo.draw(camera=cam, context=context)
        mock_poly.assert_called_once()
        assert mock_line.call_count == 4
        assert mock_circle.call_count == 4
        assert mock_outline.call_count == 4
