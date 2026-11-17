"""Unit tests for LayerInspector."""

import pytest
from PySide6.QtCore import QCoreApplication

from pacdesigner.inspector.layer_inspector import LayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.spec("F-DSN-INSPECTOR-012-C-002")
@pytest.mark.spec("F-DSN-INSPECTOR-012-C-002")
def test_layer_inspector_edits_and_undo(qapp: QCoreApplication) -> None:
    """LayerInspector displays layer properties and pushes undoable commands."""
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="sky", image="assets/backgrounds/sky.png", z_index=-20, scroll_factor_x=0.2)
    ]
    inspector = LayerInspector(layer_id="sky", context=ctx)

    assert inspector._image_edit.text() == "assets/backgrounds/sky.png"
    assert inspector._z_index_spin.value() == -20
    assert inspector._scroll_x_spin.value() == pytest.approx(0.2)

    inspector._z_index_spin.setValue(-5)
    assert ctx.scene.scenery.layers[0].z_index == -5

    inspector._repeat_x_chk.setChecked(True)
    assert ctx.scene.scenery.layers[0].repeat_x is True

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].repeat_x is False
    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].z_index == -20
