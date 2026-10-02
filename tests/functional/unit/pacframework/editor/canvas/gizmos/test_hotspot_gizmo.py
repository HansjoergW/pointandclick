"""Unit tests for pacframework.editor.canvas.gizmos.hotspot_gizmo."""

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.editor.canvas.gizmos.hotspot_gizmo import HotspotGizmo
from pacframework.editor.canvas.viewport_camera import EditorCamera
from pacframework.editor.state.editor_context import EditorContext, ElementType


def test_hotspot_gizmo_hit_test_body_and_vertex() -> None:
    """Verifies hit-testing hotspot body and vertex handles."""
    context = EditorContext.create_new(scene_id="hs_gizmo_test")
    hotspot = HotspotModel(
        id="chest",
        name="Treasure Chest",
        polygon=Polygon(
            vertices=[
                Point(x=200, y=100),
                Point(x=250, y=100),
                Point(x=250, y=140),
                Point(x=200, y=140),
            ]
        ),
        actions={"look": "A sturdy wooden chest"},
    )
    context.scene.hotspots.append(hotspot)
    cam = EditorCamera()
    gizmo = HotspotGizmo(handle_radius_pixels=6.0)

    # 1. Hit test body (unselected)
    hit = gizmo.hit_test(world_x=225.0, world_y=120.0, camera=cam, context=context)
    assert hit is not None
    assert hit.element_type == ElementType.HOTSPOT
    assert hit.element_id == "chest"
    assert hit.sub_index is None

    # 2. Select the hotspot and hit-test vertex 0 at (200, 100)
    context.select(element_type=ElementType.HOTSPOT, element_id="chest")
    vertex_hit = gizmo.hit_test(world_x=201.0, world_y=101.0, camera=cam, context=context)
    assert vertex_hit is not None
    assert vertex_hit.element_type == ElementType.HOTSPOT_VERTEX
    assert vertex_hit.element_id == "chest"
    assert vertex_hit.sub_index == 0

    # 3. Miss
    miss = gizmo.hit_test(world_x=50.0, world_y=50.0, camera=cam, context=context)
    assert miss is None


def test_hotspot_gizmo_draw() -> None:
    """Verifies drawing hotspot polygon, outline, and text label."""
    from unittest.mock import patch

    context = EditorContext.create_new(scene_id="hs_gizmo_test")
    hotspot = HotspotModel(
        id="chest",
        name="Treasure Chest",
        polygon=Polygon(
            vertices=[
                Point(x=200, y=100),
                Point(x=250, y=100),
                Point(x=250, y=140),
            ]
        ),
        actions={"look": "A sturdy wooden chest"},
    )
    context.scene.hotspots.append(hotspot)
    context.select(element_type=ElementType.HOTSPOT, element_id="chest")
    cam = EditorCamera()
    gizmo = HotspotGizmo()

    with (
        patch("arcade.draw_polygon_filled") as mock_poly,
        patch("arcade.draw_line") as mock_line,
        patch("arcade.draw_circle_filled") as mock_circle,
        patch("arcade.draw_circle_outline") as mock_outline,
        patch("arcade.draw_text") as mock_text,
    ):
        gizmo.draw(camera=cam, context=context)
        mock_poly.assert_called_once()
        assert mock_line.call_count == 3
        assert mock_circle.call_count == 3
        assert mock_outline.call_count == 3
        mock_text.assert_called_once()
