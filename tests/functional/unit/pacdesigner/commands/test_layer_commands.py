"""Unit tests for parallax layer undoable commands."""

import pytest
from PySide6.QtCore import QCoreApplication

from pacdesigner.commands.layer_commands import (
    AddLayerCommand,
    DeleteLayerCommand,
    UpdateLayerPropertyCommand,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.spec("F-DSN-HIERARCHY-006-C-002")
def test_add_and_undo_layer_command(qapp: QCoreApplication) -> None:
    """AddLayerCommand appends layer, selects it, and cleanly undoes."""
    ctx = DocumentContext()
    layer = SceneryLayerModel(id="sky", image="sky.png", z_index=-20)
    cmd = AddLayerCommand(context=ctx, layer=layer)
    ctx.push_command(command=cmd)

    assert len(ctx.scene.scenery.layers) == 1
    assert ctx.scene.scenery.layers[0].id == "sky"
    assert ctx.selected_item_id == "layer:sky"

    ctx.undo_stack.undo()
    assert len(ctx.scene.scenery.layers) == 0
    assert ctx.selected_item_id is None


def test_delete_and_undo_layer_command(qapp: QCoreApplication) -> None:
    """DeleteLayerCommand removes layer by id and restores at original index on undo."""
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="bg_far", image="far.png", z_index=-20),
        SceneryLayerModel(id="bg_mid", image="mid.png", z_index=-10),
    ]
    ctx.set_selection(item_id="layer:bg_far")
    cmd = DeleteLayerCommand(context=ctx, layer_id="bg_far")
    ctx.push_command(command=cmd)

    assert [layer.id for layer in ctx.scene.scenery.layers] == ["bg_mid"]
    assert ctx.selected_item_id is None

    ctx.undo_stack.undo()
    assert [layer.id for layer in ctx.scene.scenery.layers] == ["bg_far", "bg_mid"]


def test_update_layer_property_command(qapp: QCoreApplication) -> None:
    """UpdateLayerPropertyCommand updates target field and restores on undo."""
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [SceneryLayerModel(id="clouds", image="clouds.png", z_index=-15)]
    cmd = UpdateLayerPropertyCommand(
        context=ctx,
        layer_id="clouds",
        field_name="scroll_factor_x",
        new_value=0.25,
    )
    ctx.push_command(command=cmd)

    assert ctx.scene.scenery.layers[0].scroll_factor_x == 0.25

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].scroll_factor_x == 1.0


def test_update_layer_property_command_atomic_multi_axis_undo(qapp: QCoreApplication) -> None:
    """UpdateLayerPropertyCommand updates scale_x and scale_y atomically in one undo step."""
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [SceneryLayerModel(id="clouds", image="clouds.png", z_index=-15)]
    cmd = UpdateLayerPropertyCommand(
        context=ctx,
        layer_id="clouds",
        updates={"scale_x": 2.0, "scale_y": 1.5},
        text="Update Layer Scale",
    )
    ctx.push_command(command=cmd)

    assert ctx.scene.scenery.layers[0].scale_x == 2.0
    assert ctx.scene.scenery.layers[0].scale_y == 1.5

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].scale_x == 1.0
    assert ctx.scene.scenery.layers[0].scale_y == 1.0
