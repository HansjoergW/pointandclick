"""Tests for pacdesigner vertex and polygon commands."""

from unittest.mock import MagicMock

import pytest

from pacdesigner.commands.vertex_commands import (
    DeleteVertexCommand,
    InsertVertexCommand,
    MoveHotspotVertexCommand,
    MoveMultipleVerticesCommand,
    MovePolygonCommand,
    MoveWalkboxVertexCommand,
    ReorderVertexCommand,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import HotspotModel, PlayerSceneModel, SceneModel


def _create_mock_context() -> MagicMock:
    """Create a mock DocumentContext with a valid SceneModel."""
    walkbox = PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)])
    player = PlayerSceneModel(walkbox=walkbox)
    hs_poly = PixelPolygon(vertices=[PixelPoint(x=10, y=10), PixelPoint(x=50, y=10), PixelPoint(x=50, y=50)])
    hotspot = HotspotModel(id="hs_test", name="Test Hotspot", polygon=hs_poly, actions={})
    scene = MagicMock(spec=SceneModel)
    scene.player = player
    scene.hotspots = [hotspot]

    context = MagicMock()
    context.scene = scene
    context.get_hotspot.side_effect = lambda *, hotspot_id: hotspot if hotspot_id == "hs_test" else None
    return context


@pytest.mark.feature("F-DSN-COMMAND-UNDO-001", hash="2f4aa")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-001-C-001", hash="e6219")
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


def test_move_multiple_vertices_command_walkbox_and_hotspot() -> None:
    """Verify MoveMultipleVerticesCommand updates and restores all displaced vertices simultaneously."""
    context = _create_mock_context()

    cmd_wb = MoveMultipleVerticesCommand(
        context=context,
        target_type="walkbox",
        displacements=[
            (0, (0.0, 0.0), (5.0, 5.0)),
            (2, (100.0, 100.0), (105.0, 105.0)),
        ],
    )
    cmd_wb.redo()
    assert context.scene.player.walkbox.vertices[0].x == 5.0
    assert context.scene.player.walkbox.vertices[2].x == 105.0

    cmd_wb.undo()
    assert context.scene.player.walkbox.vertices[0].x == 0.0
    assert context.scene.player.walkbox.vertices[2].x == 100.0


@pytest.mark.feature("F-DSN-COMMAND-UNDO-003", hash="99025")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-003-C-001", hash="83215")
@pytest.mark.spec("F-DSN-COMMAND-UNDO-003-C-002", "F-DSN-PROJECT-IO-003-C-002")
def test_insert_and_delete_vertex_commands() -> None:
    """Verify InsertVertexCommand and DeleteVertexCommand insert and remove coordinates."""
    context = _create_mock_context()

    # Insert
    insert_cmd = InsertVertexCommand(
        context=context,
        target_type="walkbox",
        index=1,
        coord=(50.0, 50.0),
    )
    insert_cmd.redo()
    assert len(context.scene.player.walkbox.vertices) == 4
    assert context.scene.player.walkbox.vertices[1].x == 50.0

    insert_cmd.undo()
    assert len(context.scene.player.walkbox.vertices) == 3

    # Delete on 3-vertex polygon is rejected (< 3 vertices guard)
    del_cmd = DeleteVertexCommand(
        context=context,
        target_type="walkbox",
        index=1,
        deleted_coord=(100.0, 0.0),
    )
    del_cmd.redo()
    assert len(context.scene.player.walkbox.vertices) == 3
    assert context.scene.player.walkbox.vertices[1].x == 100.0


def test_reorder_vertex_command() -> None:
    """Verify ReorderVertexCommand shifts vertex positions."""
    context = _create_mock_context()

    reorder_cmd = ReorderVertexCommand(
        context=context,
        target_type="walkbox",
        from_index=0,
        to_index=2,
    )
    reorder_cmd.redo()
    assert context.scene.player.walkbox.vertices[2].x == 0.0

    reorder_cmd.undo()
    assert context.scene.player.walkbox.vertices[0].x == 0.0
