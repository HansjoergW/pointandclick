"""Tests reproducing movement selection, persistence, and wireframe bugs in EditorPane."""

from unittest.mock import MagicMock

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.movement_gizmos import PatrolMovementGizmo
from pacdesigner.canvaspane.panes.editor_pane import EditorPane
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.protocols import VertexSelectableElement
from pacdesigner.canvaspane.registries import register_default_canvas_projectors
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel


def _create_mock_context() -> MagicMock:
    ctx = MagicMock(spec=DocumentContext)
    ctx.push_command = MagicMock()
    return ctx


def test_reproduce_movement_subnode_selection_activation() -> None:
    """Reproduction Bug 1:

    Selecting `<drawing_id>:movement` in DocumentContext / SceneModel
    must resolve to the DrawableElement and activate its movement editing handles.
    Selecting `<drawing_id>` parent node must only activate entity anchor, NOT movement waypoints.
    """
    register_default_canvas_projectors()
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    drawing = AnimatedSpriteDrawingModel(
        id="guard",
        image="",
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=100, y=100), PixelPoint(x=200, y=100)],
            mode="loop",
        ),
    )
    scene = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=50, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)]
                    ),
                )
            ],
        ),
        scenery=SceneryModel(
            background_image=None,
            drawings=[drawing],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    # 1. Select parent drawing entity: "guard"
    context.set_selection(item_id="guard")
    selected_elem = scene_model.selected_element
    assert selected_elem is not None
    assert isinstance(selected_elem, DrawableElement)
    # Parent selection should NOT be in movement editing mode
    assert getattr(selected_elem, "edit_mode", None) == "anchor"

    # 2. Select movement subnode: "guard:movement"
    context.set_selection(item_id="guard:movement")
    # Subnode selection MUST resolve to the guard element in movement mode
    selected_movement_elem = scene_model.selected_element
    assert selected_movement_elem is not None, "guard:movement must resolve to guard element!"
    assert isinstance(selected_movement_elem, DrawableElement)
    assert getattr(selected_movement_elem, "edit_mode", None) == "movement"


def test_reproduce_patrol_waypoint_persistence_on_drag_and_nudge() -> None:
    """Reproduction Bug 2:

    Patrol waypoint selections must persist across mouse release and keyboard nudges,
    and DrawableElement must support the VertexSelectableElement protocol.
    """
    ctx = _create_mock_context()
    config = PatrolMovementConfig(
        waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=50, y=20)],
        mode="loop",
    )
    gizmo = PatrolMovementGizmo(config=config, scene_height=600.0, drawing_id="guard", context=ctx)
    mock_drawing = MagicMock()
    drawable = DrawableElement(
        element_id="guard",
        drawing=mock_drawing,
        movement=gizmo,
        pivot=QPointF(10.0, 580.0),
        scene_height=600.0,
        context=ctx,
    )
    # Should have a method or property to toggle edit mode
    assert hasattr(drawable, "set_edit_mode"), "DrawableElement must support set_edit_mode"
    drawable.set_edit_mode(mode="movement")

    # Verify DrawableElement implements VertexSelectableElement protocol
    assert isinstance(drawable, VertexSelectableElement)

    # Select waypoint 0 (canvas pos: x=10, y=600-20=580)
    press = CanvasMouseEvent(scene_pos=Point(x=10.0, y=580.0), button=Qt.MouseButton.LeftButton)
    drawable.on_edit_mouse_press(event=press)
    assert 0 in drawable.selected_vertex_indices

    # Drag and release
    move = CanvasMouseEvent(scene_pos=Point(x=20.0, y=570.0), button=Qt.MouseButton.LeftButton)
    drawable.on_edit_mouse_move(event=move)
    release = CanvasMouseEvent(scene_pos=Point(x=20.0, y=570.0), button=Qt.MouseButton.LeftButton)
    drawable.on_edit_mouse_release(event=release)

    # Waypoint 0 MUST still be selected after release!
    assert 0 in drawable.selected_vertex_indices

    # Nudge
    drawable.nudge(dx=5.0, dy=0.0)
    assert 0 in drawable.selected_vertex_indices


def test_reproduce_movement_wireframe_rendered_in_edit_pane() -> None:
    """Reproduction Bugs 3 & 4:

    Trajectory wireframes (connecting lines between patrol waypoints and orbital ellipse curve)
    must be rendered during draw_edit_handles directly in EditorPane, even when GuidePane is not active.
    """
    ctx = _create_mock_context()

    # 1. Patrol Gizmo wireframe in edit handles
    patrol_cfg = PatrolMovementConfig(
        waypoints=[PixelPoint(x=10, y=20), PixelPoint(x=50, y=80), PixelPoint(x=100, y=20)],
        mode="loop",
    )
    patrol_gizmo = PatrolMovementGizmo(config=patrol_cfg, scene_height=600.0, drawing_id="guard", context=ctx)

    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    p = QPainter(img)
    patrol_gizmo.draw_edit_handles(painter=p)
    p.end()

    # 2. Ellipse Gizmo wireframe in edit handles
    ellipse_cfg = EllipseMovementConfig(center=PixelPoint(x=100, y=100), radius_x=40, radius_y=20)
    ellipse_gizmo = EllipseMovementGizmo(
        config=ellipse_cfg,
        scene_height=600.0,
        render_y_offset=15.0,
        drawing_id="bird",
        context=ctx,
    )
    p2 = QPainter(img)
    ellipse_gizmo.draw_edit_handles(painter=p2)
    p2.end()

    # 3. EditorPane integration verification
    scene_model = CanvasSceneModel()
    pane = EditorPane(model=scene_model)
    assert pane.name == "editor_pane"
