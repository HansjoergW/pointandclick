"""Unit tests for CoordinateListWidget."""

from PySide6.QtWidgets import QDoubleSpinBox

from pacdesigner.inspector.coordinate_list_widget import (
    CoordinateListAdapterProtocol,
    CoordinateListWidget,
)
from pacdesigner.inspector.polygon_adapters import WalkboxPolygonAdapter
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon


def test_coordinate_list_widget_initialization_and_refresh(qapp: object) -> None:
    """Verify CoordinateListWidget populates row spinboxes and buttons."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=10.0, y=20.0),
            Point(x=110.0, y=20.0),
            Point(x=110.0, y=120.0),
            Point(x=10.0, y=120.0),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    assert isinstance(adapter, CoordinateListAdapterProtocol)

    widget = CoordinateListWidget(adapter=adapter, label_prefix="#", add_button_label="+ Add Point")

    assert len(widget._spinners) == 4
    assert len(widget._row_widgets) == 4
    assert widget._spinners[0][0].value() == 10.0
    assert widget._spinners[0][1].value() == 20.0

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


def test_coordinate_list_widget_selection_and_signals(qapp: object) -> None:
    """Verify coordinate row selection and signal emissions."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=0.0, y=0.0),
            Point(x=100.0, y=0.0),
            Point(x=100.0, y=100.0),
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
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=0.0, y=0.0),
            Point(x=100.0, y=0.0),
            Point(x=100.0, y=100.0),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    x_spin, _ = widget._spinners[0]
    assert isinstance(x_spin, QDoubleSpinBox)

    # Realtime change
    x_spin.setValue(45.0)
    assert ctx.scene.player.walkbox.vertices[0].x == 45.0
    assert ctx.undo_stack.count() == 0

    # Commit on editingFinished
    x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1

    # Undo reverts to original
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 0.0


def test_coordinate_list_widget_reorder_add_delete(qapp: object) -> None:
    """Verify inline reordering, add, and delete commands with Undo/Redo."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=10.0, y=10.0),
            Point(x=20.0, y=20.0),
            Point(x=30.0, y=30.0),
            Point(x=40.0, y=40.0),
        ]
    )
    adapter = WalkboxPolygonAdapter(context=ctx)
    widget = CoordinateListWidget(adapter=adapter)

    # Reorder down (move index 0 down to index 1)
    widget._down_buttons[0].click()
    assert ctx.scene.player.walkbox.vertices[0].x == 20.0
    assert ctx.scene.player.walkbox.vertices[1].x == 10.0
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 10.0

    # Add coordinate at end
    widget.set_selected_vertex(index=3)
    widget._add_btn.click()
    assert len(ctx.scene.player.walkbox.vertices) == 5
    assert ctx.scene.player.walkbox.vertices[-1].x == 90.0  # 40.0 + 50.0

    # Delete coordinate
    widget._del_buttons[4].click()
    assert len(ctx.scene.player.walkbox.vertices) == 4

    # Delete down to min_coordinates (3)
    widget._del_buttons[3].click()
    assert len(ctx.scene.player.walkbox.vertices) == 3
    # Delete buttons now disabled
    assert not widget._del_buttons[0].isEnabled()
    assert not widget._del_buttons[1].isEnabled()
    assert not widget._del_buttons[2].isEnabled()
