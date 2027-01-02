"""Tests for pacdesigner hotspot property and entity commands."""

from unittest.mock import MagicMock

import pytest

from pacdesigner.commands.hotspot_commands import (
    AddHotspotCommand,
    RemoveHotspotCommand,
    UpdateHotspotPropertyCommand,
)
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.scene.models import SceneModel


def _create_mock_context() -> tuple[MagicMock, HotspotModel]:
    """Create a mock DocumentContext with a HotspotModel."""
    hs_poly = PixelPolygon(vertices=[PixelPoint(x=10, y=10), PixelPoint(x=50, y=10), PixelPoint(x=50, y=50)])
    hotspot = HotspotModel(
        id="hs_door",
        name="Old Door",
        polygon=hs_poly,
        walk_to=PixelPoint(x=30, y=10),
        actions={"look": "A sturdy wooden door."},
    )
    scene = MagicMock(spec=SceneModel)
    scene.hotspots = [hotspot]

    context = MagicMock()
    context.scene = scene
    context.selected_item_id = None
    context.get_hotspot.side_effect = lambda *, hotspot_id: next(
        (h for h in scene.hotspots if h.id == hotspot_id), None
    )
    return context, hotspot


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-002", hash="55db1")
def test_update_hotspot_property_command_redo_and_undo() -> None:
    """Verify UpdateHotspotPropertyCommand modifies properties on redo and reverts on undo."""
    context, hotspot = _create_mock_context()

    cmd = UpdateHotspotPropertyCommand(
        context=context,
        hotspot_id="hs_door",
        name="New Door Name",
        walk_to=PixelPoint(x=35, y=15),
    )

    cmd.redo()
    assert hotspot.name == "New Door Name"
    assert hotspot.walk_to is not None
    assert hotspot.walk_to.x == 35.0
    context.hotspot_changed.emit.assert_called_with("hs_door")

    cmd.undo()
    assert hotspot.name == "Old Door"
    assert hotspot.walk_to.x == 30.0


@pytest.mark.feature("F-DSN-COMMAND-UNDO-002", hash="89803")
@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-002", hash="7c0ec")
def test_add_hotspot_command_redo_and_undo() -> None:
    """Verify AddHotspotCommand appends hotspot on redo and removes on undo."""
    context, _ = _create_mock_context()
    new_hs = HotspotModel(
        id="hs_window",
        name="Window",
        polygon=PixelPolygon(vertices=[PixelPoint(x=60, y=60), PixelPoint(x=80, y=80), PixelPoint(x=60, y=80)]),
        actions={},
    )

    cmd = AddHotspotCommand(context=context, hotspot=new_hs)

    cmd.redo()
    assert new_hs in context.scene.hotspots
    context.hotspot_changed.emit.assert_called_with("hs_window")

    cmd.undo()
    assert new_hs not in context.scene.hotspots


@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-001", hash="5ee90")
def test_remove_hotspot_command_redo_and_undo() -> None:
    """Verify RemoveHotspotCommand removes hotspot on redo and restores on undo."""
    context, hotspot = _create_mock_context()

    cmd = RemoveHotspotCommand(context=context, hotspot_id="hs_door")

    cmd.redo()
    assert not any(h.id == "hs_door" for h in context.scene.hotspots)
    context.hotspot_changed.emit.assert_called_with("hs_door")

    cmd.undo()
    restored = context.get_hotspot(hotspot_id="hs_door")
    assert restored is not None
    assert restored.name == "Old Door"


def test_move_hotspot_geometry_command_redo_and_undo() -> None:
    """Verify MoveHotspotGeometryCommand updates vertices and walk_to with undo/redo."""
    context, hotspot = _create_mock_context()
    from pacdesigner.commands.hotspot_commands import MoveHotspotGeometryCommand

    cmd = MoveHotspotGeometryCommand(
        context=context,
        hotspot_id=hotspot.id,
        vertex_displacements=[(0, (10, 10), (25, 35))],
        walk_to_displacement=((15, 20), (30, 45)),
    )

    cmd.redo()
    assert hotspot.polygon is not None
    assert hotspot.polygon.vertices[0].x == 25.0
    assert hotspot.polygon.vertices[0].y == 35.0
    assert hotspot.walk_to is not None
    assert hotspot.walk_to.x == 30.0
    assert hotspot.walk_to.y == 45.0

    cmd.undo()
    assert hotspot.polygon is not None
    assert hotspot.polygon.vertices[0].x == 10.0
    assert hotspot.polygon.vertices[0].y == 10.0
    assert hotspot.walk_to is not None
    assert hotspot.walk_to.x == 15.0
    assert hotspot.walk_to.y == 20.0


def test_embedded_hotspot_mutation_persists_on_parent_drawing() -> None:
    """Verify editing an embedded drawing hotspot mutates drawing.hotspot directly."""
    from pacdesigner.commands.hotspot_commands import MoveHotspotGeometryCommand, UpdateHotspotPropertyCommand
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="desk_prop",
        image="desk.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=50, y=50)),
        hotspot=EmbeddedHotspotModel(
            id="hs_desk",
            name="Old Desk",
            walk_to=PixelPoint(x=10, y=10),
            actions={},
        ),
    )
    ctx.scene.scenery.drawings = [drawing]

    cmd_prop = UpdateHotspotPropertyCommand(
        context=ctx,
        hotspot_id="hs_desk",
        name="New Desk",
    )
    cmd_prop.redo()
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "New Desk"
    cmd_prop.undo()
    assert drawing.hotspot.name == "Old Desk"

    cmd_geom = MoveHotspotGeometryCommand(
        context=ctx,
        hotspot_id="hs_desk",
        vertex_displacements=[],
        walk_to_displacement=((10, 10), (25, 30)),
    )
    cmd_geom.redo()
    assert drawing.hotspot.walk_to == PixelPoint(x=25, y=30)
    cmd_geom.undo()
    assert drawing.hotspot.walk_to == PixelPoint(x=10, y=10)


def test_update_drawing_embedded_hotspot_command_redo_and_undo() -> None:
    """UpdateDrawingEmbeddedHotspotCommand updates name/walk_to atomically with undo/redo."""
    from pacdesigner.commands.hotspot_commands import UpdateDrawingEmbeddedHotspotCommand
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="old_man",
        image="man.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=50, y=50)),
        hotspot=EmbeddedHotspotModel(
            id="hs_man",
            name="Old Man",
            walk_to=PixelPoint(x=10, y=20),
            actions={},
        ),
    )
    ctx.scene.scenery.drawings = [drawing]

    drawing_events: list[str] = []
    hotspot_events: list[str] = []
    ctx.drawing_changed.connect(drawing_events.append)
    ctx.hotspot_changed.connect(hotspot_events.append)

    ctx.push_command(
        command=UpdateDrawingEmbeddedHotspotCommand(
            context=ctx,
            drawing_id="old_man",
            new_name="Wise Elder",
            update_name=True,
        )
    )
    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Wise Elder"
    assert drawing_events == ["old_man"]
    assert hotspot_events == ["hs_man"]

    ctx.undo_stack.undo()
    assert drawing.hotspot.name == "Old Man"

    # Explicit old_walk_to after live preview
    drawing.hotspot.walk_to = PixelPoint(x=45, y=55)
    ctx.push_command(
        command=UpdateDrawingEmbeddedHotspotCommand(
            context=ctx,
            drawing_id="old_man",
            new_walk_to=PixelPoint(x=45, y=55),
            old_walk_to=PixelPoint(x=10, y=20),
            update_walk_to=True,
        )
    )
    assert drawing.hotspot.walk_to == PixelPoint(x=45, y=55)
    ctx.undo_stack.undo()
    assert drawing.hotspot.walk_to == PixelPoint(x=10, y=20)
    ctx.undo_stack.redo()
    assert drawing.hotspot.walk_to == PixelPoint(x=45, y=55)
