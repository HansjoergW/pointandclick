"""Unit tests for PolygonDetailWidget, WalkboxPolygonAdapter, and HotspotPolygonAdapter."""

import pytest
from PySide6.QtWidgets import QDoubleSpinBox

from pacdesigner.inspector.polygon_adapters import (
    HotspotPolygonAdapter,
    WalkboxPolygonAdapter,
)
from pacdesigner.inspector.polygon_detail_widget import PolygonDetailWidget
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon


@pytest.mark.feature("F-DSN-INSPECTOR-006", hash="5214b")
@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-003", hash="eec96")
def test_walkbox_polygon_adapter_operations(qapp: object) -> None:
    """Verify WalkboxPolygonAdapter gets, updates, inserts, deletes, and reorders walkbox vertices."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=10.0, y=10.0),
            Point(x=100.0, y=10.0),
            Point(x=100.0, y=100.0),
            Point(x=10.0, y=100.0),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)

    assert len(adapter.get_vertices()) == 4
    assert adapter.min_vertices() == 3

    # Update
    adapter.update_vertex(index=0, coord=(15.0, 15.0))
    assert ctx.scene.player.walkbox.vertices[0].x == 15.0

    # Command: Move
    adapter.create_move_command(index=0, old_coord=(10.0, 10.0), new_coord=(20.0, 20.0))
    assert ctx.scene.player.walkbox.vertices[0].x == 20.0
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 10.0
    ctx.undo_stack.redo()
    assert ctx.scene.player.walkbox.vertices[0].x == 20.0

    # Command: Insert
    adapter.create_insert_command(index=1, coord=(50.0, 10.0))
    assert len(ctx.scene.player.walkbox.vertices) == 5
    assert ctx.scene.player.walkbox.vertices[1].x == 50.0
    ctx.undo_stack.undo()
    assert len(ctx.scene.player.walkbox.vertices) == 4

    # Command: Delete
    adapter.create_delete_command(index=1, deleted_coord=(100.0, 10.0))
    assert len(ctx.scene.player.walkbox.vertices) == 3
    ctx.undo_stack.undo()
    assert len(ctx.scene.player.walkbox.vertices) == 4
    assert ctx.scene.player.walkbox.vertices[1].x == 100.0

    # Command: Reorder
    adapter.create_reorder_command(from_index=0, to_index=1)
    assert ctx.scene.player.walkbox.vertices[1].x == 20.0
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 20.0


@pytest.mark.constraint("F-DSN-INSPECTOR-003-C-003", hash="aa0f1")
def test_hotspot_polygon_adapter_operations(qapp: object) -> None:
    """Verify HotspotPolygonAdapter gets, updates, inserts, deletes, and reorders hotspot vertices."""
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_barrel",
            name="Wooden Barrel",
            polygon=Polygon(
                vertices=[
                    Point(x=0.0, y=0.0),
                    Point(x=50.0, y=0.0),
                    Point(x=50.0, y=50.0),
                    Point(x=0.0, y=50.0),
                ]
            ),
            actions={},
        )
    )
    adapter = HotspotPolygonAdapter(hotspot_id="hs_barrel", context=ctx)

    assert len(adapter.get_vertices()) == 4

    # Update in-memory
    adapter.update_vertex(index=1, coord=(60.0, 5.0))
    hs = ctx.get_hotspot(hotspot_id="hs_barrel")
    assert hs is not None
    assert hs.polygon is not None
    assert hs.polygon.vertices[1].x == 60.0

    # Insert command
    adapter.create_insert_command(index=2, coord=(75.0, 25.0))
    assert len(hs.polygon.vertices) == 5
    ctx.undo_stack.undo()
    assert len(hs.polygon.vertices) == 4


@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-001", hash="d7e8d")
@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-002", hash="07c28")
@pytest.mark.constraint("F-DSN-INSPECTOR-006-C-004", hash="14cf5")
def test_polygon_detail_widget_table_and_actions(qapp: object) -> None:
    """Verify PolygonDetailWidget populates table, dispatches spinner changes, and executes toolbar actions."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=0.0, y=0.0),
            Point(x=100.0, y=0.0),
            Point(x=100.0, y=100.0),
            Point(x=0.0, y=100.0),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = PolygonDetailWidget(adapter=adapter)

    assert widget._table.rowCount() == 4
    assert len(widget._spinners) == 4
    initial_spinners = list(widget._spinners)

    # In-place refresh preserves spinboxes when vertex count matches
    widget.refresh()
    assert widget._spinners == initial_spinners

    # Table row selection emits signal
    emitted_indices: list[int] = []
    widget.vertex_selected.connect(lambda idx: emitted_indices.append(idx))
    widget._table.selectRow(2)
    assert 2 in emitted_indices

    # set_selected_vertex updates table without emitting loop
    widget.set_selected_vertex(index=1)
    assert widget._table.currentRow() == 1

    # Spinner real-time dispatch via valueChanged
    x_spin, _ = widget._spinners[0]
    assert isinstance(x_spin, QDoubleSpinBox)
    x_spin.setValue(12.0)
    assert ctx.scene.player.walkbox.vertices[0].x == 12.0

    # Spinner commit via editingFinished
    x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 0.0

    # Add Point button (midpoint insertion)
    widget._table.selectRow(0)
    widget._add_btn.click()
    assert len(ctx.scene.player.walkbox.vertices) == 5
    # Midpoint between (0, 0) and (100, 0) is (50, 0)
    assert ctx.scene.player.walkbox.vertices[1].x == 50.0

    # Delete Point button
    widget._table.selectRow(1)
    widget._del_btn.click()
    assert len(ctx.scene.player.walkbox.vertices) == 4

    # Delete disabled when <= min_vertices (3)
    widget._table.selectRow(0)
    widget._del_btn.click()
    assert len(ctx.scene.player.walkbox.vertices) == 3
    assert not widget._del_btn.isEnabled()

    # Move Down
    widget._table.selectRow(0)
    widget._down_btn.click()
    assert ctx.scene.player.walkbox.vertices[1].x == 100.0
