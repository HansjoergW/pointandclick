"""Unit tests for CoordinateListWidget."""

import pytest
from PySide6.QtWidgets import QSpinBox

from pacdesigner.inspector.coordinate_list_widget import (
    CoordinateListAdapterProtocol,
    CoordinateListWidget,
)
from pacdesigner.inspector.polygon_adapters import (
    HotspotPolygonAdapter,
    WalkboxPolygonAdapter,
)
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon


@pytest.mark.feature("F-DSN-INSPECTOR-006", hash="5214b")
@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-001", hash="1b1d8")
def test_coordinate_list_widget_initialization_and_refresh(qapp: object) -> None:
    """Verify CoordinateListWidget populates row spinboxes and buttons."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=10, y=20),
            PixelPoint(x=110, y=20),
            PixelPoint(x=110, y=120),
            PixelPoint(x=10, y=120),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    assert isinstance(adapter, CoordinateListAdapterProtocol)

    widget = CoordinateListWidget(adapter=adapter, label_prefix="#", add_button_label="+ Add Point")

    assert len(widget._spinners) == 4
    assert len(widget._row_widgets) == 4
    assert isinstance(widget._spinners[0][0], QSpinBox)
    assert isinstance(widget._spinners[0][1], QSpinBox)
    assert widget._spinners[0][0].value() == 10
    assert widget._spinners[0][1].value() == 20

    # Inline button state constraints:
    # First row has disabled up button
    assert not widget._up_buttons[0].isEnabled()
    assert widget._down_buttons[0].isEnabled()
    # Last row has disabled down button
    assert widget._up_buttons[3].isEnabled()
    assert not widget._down_buttons[3].isEnabled()
    # All delete buttons enabled since count (4) > min_coordinates (3)
    assert widget._del_buttons[0].isEnabled()

    # In-place refresh preserves spinners when count matches
    initial_spinners = list(widget._spinners)
    widget.refresh()
    assert widget._spinners == initial_spinners


@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-002", hash="07c28")
def test_coordinate_list_widget_selection_and_signals(qapp: object) -> None:
    """Verify coordinate row selection and signal emissions."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=100, y=0),
            PixelPoint(x=100, y=100),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    emitted: list[int] = []
    widget.vertex_selected.connect(lambda idx: emitted.append(idx))

    # External selection highlight
    widget.set_selected_vertex(index=1)
    assert widget._selected_index == 1
    assert "background-color" in widget._row_widgets[1].styleSheet()
    assert widget._row_widgets[0].styleSheet() == ""

    # Row click handler emits signal
    widget._on_row_clicked(index=2)
    assert 2 in emitted
    assert widget._selected_index == 2


def test_coordinate_list_widget_spinbox_dispatch_and_commit(qapp: object) -> None:
    """Verify two-tier dispatch: valueChanged updates in-memory, editingFinished commits undo command."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=100, y=0),
            PixelPoint(x=100, y=100),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    x_spin, _ = widget._spinners[0]
    assert isinstance(x_spin, QSpinBox)

    # Realtime change
    x_spin.setValue(45)
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 45
    assert ctx.undo_stack.count() == 0

    # Commit on editingFinished
    x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1

    # Undo reverts to original
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 0


def test_coordinate_list_widget_realtime_typing_preserves_focus(qapp: object) -> None:
    """Verify typing digits in spinbox does not lose focus or steal line edit focus."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=10, y=20),
            PixelPoint(x=30, y=40),
            PixelPoint(x=50, y=60),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    x_spin, _ = widget._spinners[0]
    # When keyboard tracking is enabled, typing immediately updates and calls update_coordinate
    # but keyboardTracking should be False so user can type freely without real-time interrupt
    assert x_spin.keyboardTracking() is False


@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-004", hash="14cf5")
def test_coordinate_list_widget_reorder_add_delete(qapp: object) -> None:
    """Verify inline reordering, add, and delete commands with Undo/Redo."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=10, y=10),
            PixelPoint(x=20, y=20),
            PixelPoint(x=30, y=30),
            PixelPoint(x=40, y=40),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    # Reorder down (move index 0 down to index 1)
    widget._down_buttons[0].click()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 20
    assert ctx.scene.player.walkboxes[0].polygon.vertices[1].x == 10
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10

    # Add coordinate at end
    widget.set_selected_vertex(index=3)
    widget._add_btn.click()
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 5
    assert ctx.scene.player.walkboxes[0].polygon.vertices[-1].x == 90  # 40 + 50

    # Delete coordinate
    widget._del_buttons[4].click()
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 4

    # Delete down to min_coordinates (3)
    widget._del_buttons[3].click()
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 3
    # Delete buttons now disabled
    assert not widget._del_buttons[0].isEnabled()
    assert not widget._del_buttons[1].isEnabled()
    assert not widget._del_buttons[2].isEnabled()


@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-003", hash="eec96")
def test_walkbox_polygon_adapter_full_operations(qapp: object) -> None:
    """Verify WalkboxPolygonAdapter gets, updates, inserts, deletes, and reorders walkbox vertices."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=10, y=10),
            PixelPoint(x=100, y=100),
            PixelPoint(x=10, y=100),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)

    assert len(adapter.get_coordinates()) == 3
    assert adapter.min_coordinates() == 3

    # Update
    adapter.update_coordinate(index=0, coord=(15, 15))
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 15

    # Command: Move
    adapter.create_move_command(index=0, old_coord=(10, 10), new_coord=(20, 20))
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 20
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 10
    ctx.undo_stack.redo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 20

    # Command: Insert
    adapter.create_insert_command(index=1, coord=(50, 10))
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 4
    assert ctx.scene.player.walkboxes[0].polygon.vertices[1].x == 50
    ctx.undo_stack.undo()
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 3

    # Command: Delete on 3-vertex polygon is rejected (< 3 vertices guard)
    adapter.create_delete_command(index=1, deleted_coord=(100, 100))
    assert len(ctx.scene.player.walkboxes[0].polygon.vertices) == 3

    # Command: Reorder
    adapter.create_reorder_command(from_index=0, to_index=1)
    assert ctx.scene.player.walkboxes[0].polygon.vertices[1].x == 20
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 20


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-003", hash="aa0f1")
def test_hotspot_polygon_adapter_full_operations(qapp: object) -> None:
    """Verify HotspotPolygonAdapter gets, updates, inserts, deletes, and reorders hotspot vertices."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_barrel",
            name="Wooden Barrel",
            polygon=PixelPolygon(
                vertices=[
                    PixelPoint(x=0, y=0),
                    PixelPoint(x=50, y=0),
                    PixelPoint(x=50, y=50),
                    PixelPoint(x=0, y=50),
                ]
            ),
            actions={},
        )
    )
    adapter = HotspotPolygonAdapter(hotspot_id="hs_barrel", context=ctx)

    assert len(adapter.get_coordinates()) == 4
    assert adapter.min_coordinates() == 3

    # Update in-memory
    adapter.update_coordinate(index=1, coord=(60, 5))
    hs = ctx.get_hotspot(hotspot_id="hs_barrel")
    assert hs is not None
    assert hs.polygon is not None
    assert hs.polygon.vertices[1].x == 60

    # Command: Move
    adapter.create_move_command(index=1, old_coord=(50, 0), new_coord=(65, 10))
    assert hs.polygon.vertices[1].x == 65
    ctx.undo_stack.undo()
    assert hs.polygon.vertices[1].x == 50

    # Command: Insert
    adapter.create_insert_command(index=2, coord=(75, 25))
    assert len(hs.polygon.vertices) == 5
    ctx.undo_stack.undo()
    assert len(hs.polygon.vertices) == 4

    # Command: Delete
    adapter.create_delete_command(index=2, deleted_coord=(50, 50))
    assert len(hs.polygon.vertices) == 3
    ctx.undo_stack.undo()
    assert len(hs.polygon.vertices) == 4

    # Command: Reorder
    adapter.create_reorder_command(from_index=0, to_index=1)
    assert hs.polygon.vertices[1].x == 0
    ctx.undo_stack.undo()
    assert hs.polygon.vertices[0].x == 0


def test_coordinate_list_widget_refresh_syncs_start_values_after_undo(qapp: object) -> None:
    """Verify in-place refresh synchronizes _start_values so subsequent blur does not push a ghost command."""
    ctx = DocumentContext()
    ctx.scene.player.walkboxes[0].polygon = PixelPolygon(
        vertices=[
            PixelPoint(x=0, y=0),
            PixelPoint(x=100, y=0),
            PixelPoint(x=100, y=100),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    x_spin, _ = widget._spinners[0]
    x_spin.setValue(45)
    x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 45

    # Undo and refresh widget in-place (simulating signal-driven refresh after Ctrl+Z)
    ctx.undo_stack.undo()
    widget.refresh()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 0
    assert x_spin.value() == 0

    # Subsequent editingFinished on focus loss must NOT push a spurious reverse command
    x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert ctx.undo_stack.index() == 0
    assert not ctx.undo_stack.canUndo()
    assert ctx.undo_stack.canRedo()
    assert ctx.scene.player.walkboxes[0].polygon.vertices[0].x == 0
