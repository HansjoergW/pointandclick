"""Tests for pacdesigner vertex and polygon commands."""

from unittest.mock import MagicMock

from pacdesigner.commands.vertex_commands import (
    MoveHotspotVertexCommand,
    MovePolygonCommand,
    MoveWalkboxVertexCommand,
)
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel, PlayerSceneModel, SceneModel


def _create_mock_context() -> MagicMock:
    """Create a mock DocumentContext with a valid SceneModel."""
    walkbox = Polygon(vertices=[Point(x=0.0, y=0.0), Point(x=100.0, y=0.0), Point(x=100.0, y=100.0)])
    player = PlayerSceneModel(walkbox=walkbox)
    hs_poly = Polygon(vertices=[Point(x=10.0, y=10.0), Point(x=50.0, y=10.0), Point(x=50.0, y=50.0)])
    hotspot = HotspotModel(id="hs_test", name="Test Hotspot", polygon=hs_poly, actions={})
    scene = MagicMock(spec=SceneModel)
    scene.player = player
    scene.hotspots = [hotspot]

    context = MagicMock()
    context.scene = scene
    context.get_hotspot.side_effect = lambda *, hotspot_id: hotspot if hotspot_id == "hs_test" else None
    return context


def test_move_walkbox_vertex_command_redo_and_undo() -> None:
    """Verify MoveWalkboxVertexCommand updates vertex on redo and restores on undo."""
    context = _create_mock_context()
    cmd = MoveWalkboxVertexCommand(
        context=context,
        index=1,
        old_coord=(100.0, 0.0),
        new_coord=(150.0, 20.0),
    )

    cmd.redo()
    assert context.scene.player.walkbox.vertices[1].x == 150.0
    assert context.scene.player.walkbox.vertices[1].y == 20.0
    context.walkbox_changed.emit.assert_called_once()

    context.walkbox_changed.emit.reset_mock()
    cmd.undo()
    assert context.scene.player.walkbox.vertices[1].x == 100.0
    assert context.scene.player.walkbox.vertices[1].y == 0.0
    context.walkbox_changed.emit.assert_called_once()


def test_move_hotspot_vertex_command_redo_and_undo() -> None:
    """Verify MoveHotspotVertexCommand updates vertex on redo and restores on undo."""
    context = _create_mock_context()
    cmd = MoveHotspotVertexCommand(
        context=context,
        hotspot_id="hs_test",
        index=0,
        old_coord=(10.0, 10.0),
        new_coord=(25.0, 30.0),
    )

    cmd.redo()
    hs = context.get_hotspot(hotspot_id="hs_test")
    assert hs is not None
    assert hs.polygon.vertices[0].x == 25.0
    assert hs.polygon.vertices[0].y == 30.0
    context.hotspot_changed.emit.assert_called_once_with("hs_test")

    context.hotspot_changed.emit.reset_mock()
    cmd.undo()
    assert hs.polygon.vertices[0].x == 10.0
    assert hs.polygon.vertices[0].y == 10.0
    context.hotspot_changed.emit.assert_called_once_with("hs_test")


def test_move_polygon_command_walkbox_and_hotspot() -> None:
    """Verify MovePolygonCommand applies and reverts full polygon translations."""
    context = _create_mock_context()

    old_wb = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0)]
    new_wb = [(10.0, 10.0), (110.0, 10.0), (110.0, 110.0)]
    cmd_wb = MovePolygonCommand(
        context=context,
        target_type="walkbox",
        old_polygon=old_wb,
        new_polygon=new_wb,
    )

    cmd_wb.redo()
    assert context.scene.player.walkbox.vertices[0].x == 10.0
    context.walkbox_changed.emit.assert_called_once()

    cmd_wb.undo()
    assert context.scene.player.walkbox.vertices[0].x == 0.0

    # Hotspot polygon translation
    old_hs = [(10.0, 10.0), (50.0, 10.0), (50.0, 50.0)]
    new_hs = [(20.0, 20.0), (60.0, 20.0), (60.0, 60.0)]
    cmd_hs = MovePolygonCommand(
        context=context,
        target_type="hotspot",
        target_id="hs_test",
        old_polygon=old_hs,
        new_polygon=new_hs,
    )

    cmd_hs.redo()
    hs = context.get_hotspot(hotspot_id="hs_test")
    assert hs is not None
    assert hs.polygon.vertices[0].x == 20.0
    context.hotspot_changed.emit.assert_called_with("hs_test")

    cmd_hs.undo()
    assert hs.polygon.vertices[0].x == 10.0
