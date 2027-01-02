"""Tests for pacdesigner hotspot property and entity commands."""

from unittest.mock import MagicMock

import pytest

from pacdesigner.commands.hotspot_commands import (
    AddHotspotCommand,
    RemoveHotspotCommand,
    UpdateHotspotPropertyCommand,
)
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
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
        position=PixelPoint(x=25, y=0),
        width=50,
        height=50,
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
    from pacframework.core.navigation.pixel_geometry import PixelPoint
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="old_man",
        image="man.png",
        position=PixelPoint(x=25, y=0),
        width=50,
        height=50,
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


@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-003", hash="56cce")
def test_update_hotspot_property_command_metadata_and_none_clearing() -> None:
    """UpdateHotspotPropertyCommand atomically updates/clears metadata and emits drawing_changed on embedded targets."""
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    drawing = StaticImageDrawingModel(
        id="crate_prop",
        image="crate.png",
        position=PixelPoint(x=10, y=10),
        width=40,
        height=40,
        hotspot=EmbeddedHotspotModel(
            id="hs_crate",
            name="Crate",
            name_key="scene.crate",
            walk_to=PixelPoint(x=20, y=30),
            actions={"look": "A wooden crate."},
            enabled=True,
            visible_if="has_lamp",
        ),
    )
    ctx.scene.scenery.drawings = [drawing]

    drawing_events: list[str] = []
    hotspot_events: list[str] = []
    ctx.drawing_changed.connect(drawing_events.append)
    ctx.hotspot_changed.connect(hotspot_events.append)

    # Update name_key, enabled, visible_if and explicitly clear walk_to to None
    cmd = UpdateHotspotPropertyCommand(
        context=ctx,
        hotspot_id="hs_crate",
        name_key=None,
        walk_to=None,
        enabled=False,
        visible_if="is_night",
    )
    ctx.push_command(command=cmd)

    assert drawing.hotspot is not None
    assert drawing.hotspot.name == "Crate"  # Unset -> unchanged
    assert drawing.hotspot.name_key is None
    assert drawing.hotspot.walk_to is None
    assert drawing.hotspot.enabled is False
    assert drawing.hotspot.visible_if == "is_night"
    assert hotspot_events == ["hs_crate"]
    assert drawing_events == ["crate_prop"]

    ctx.undo_stack.undo()
    assert drawing.hotspot.name_key == "scene.crate"
    assert drawing.hotspot.walk_to == PixelPoint(x=20, y=30)
    assert drawing.hotspot.enabled is True
    assert drawing.hotspot.visible_if == "has_lamp"

    ctx.undo_stack.redo()
    assert drawing.hotspot.name_key is None
    assert drawing.hotspot.walk_to is None
    assert drawing.hotspot.enabled is False
    assert drawing.hotspot.visible_if == "is_night"


@pytest.mark.constraint("F-DSN-COMMAND-UNDO-002-C-004", hash="46a53")
def test_hotspot_action_crud_commands_standalone_and_embedded() -> None:
    """Add/Update/Remove action commands mutate and reverse cleanly on standalone and embedded hotspots."""
    from pacdesigner.commands.cutscene_commands import UpdateHotspotActionCommand
    from pacdesigner.commands.hotspot_commands import AddHotspotActionCommand, RemoveHotspotActionCommand
    from pacdesigner.state.document_context import DocumentContext
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    standalone = HotspotModel(
        id="hs_sign",
        name="Sign",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
        actions={"look": "Old sign."},
    )
    drawing = StaticImageDrawingModel(
        id="npc_guard",
        image="guard.png",
        position=PixelPoint(x=50, y=20),
        width=32,
        height=64,
        hotspot=EmbeddedHotspotModel(
            id="hs_guard",
            name="Guard",
            actions={},
        ),
    )
    ctx.scene.hotspots = [standalone]
    ctx.scene.scenery.drawings = [drawing]

    drawing_events: list[str] = []
    hotspot_events: list[str] = []
    ctx.drawing_changed.connect(drawing_events.append)
    ctx.hotspot_changed.connect(hotspot_events.append)

    # Standalone: add -> update -> remove -> undo all
    ctx.push_command(command=AddHotspotActionCommand(context=ctx, hotspot_id="hs_sign", verb="use", action_value=""))
    assert standalone.actions["use"] == ""
    ctx.push_command(
        command=UpdateHotspotActionCommand(context=ctx, hotspot_id="hs_sign", verb="use", action_value="ink:touch_sign")
    )
    assert standalone.actions["use"] == "ink:touch_sign"
    ctx.push_command(command=RemoveHotspotActionCommand(context=ctx, hotspot_id="hs_sign", verb="use"))
    assert "use" not in standalone.actions

    ctx.undo_stack.undo()
    assert standalone.actions["use"] == "ink:touch_sign"
    ctx.undo_stack.undo()
    assert standalone.actions["use"] == ""
    ctx.undo_stack.undo()
    assert "use" not in standalone.actions

    # Embedded: add -> update -> remove emits both hotspot_changed and drawing_changed
    drawing_events.clear()
    hotspot_events.clear()
    ctx.push_command(
        command=AddHotspotActionCommand(context=ctx, hotspot_id="hs_guard", verb="talk", action_value="ink:guard_chat")
    )
    assert drawing.hotspot is not None
    assert drawing.hotspot.actions["talk"] == "ink:guard_chat"
    assert drawing_events == ["npc_guard"]
    assert hotspot_events == ["hs_guard"]

    ctx.push_command(
        command=UpdateHotspotActionCommand(
            context=ctx, hotspot_id="hs_guard", verb="talk", action_value="cutscene:intro"
        )
    )
    assert drawing.hotspot.actions["talk"] == "cutscene:intro"
    assert len(drawing_events) == 2

    ctx.push_command(command=RemoveHotspotActionCommand(context=ctx, hotspot_id="hs_guard", verb="talk"))
    assert "talk" not in drawing.hotspot.actions
    assert len(drawing_events) == 3

    ctx.undo_stack.undo()
    assert drawing.hotspot.actions["talk"] == "cutscene:intro"
    ctx.undo_stack.undo()
    assert drawing.hotspot.actions["talk"] == "ink:guard_chat"
    ctx.undo_stack.undo()
    assert "talk" not in drawing.hotspot.actions
