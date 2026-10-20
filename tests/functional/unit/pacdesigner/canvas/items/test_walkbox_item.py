"""Unit tests for WalkboxGraphicsItem and VertexHandleItem."""

import pytest
from PySide6.QtCore import QPointF

from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem


@pytest.mark.feature("F-DSN-CANVAS-003", hash="75370")
@pytest.mark.constraint("F-DSN-CANVAS-003-C-001", hash="b9ed1")
def test_walkbox_graphics_item_handles(qapp: object) -> None:
    """Verify walkbox item creates handles and notifies on movement."""
    moved_coords: list[list[tuple[float, float]]] = []

    item = WalkboxGraphicsItem(
        vertices=[(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)],
        on_vertices_changed=lambda coords: moved_coords.append(coords),
    )

    assert len(item._handles) == 4
    assert item._handles[0].vertex_index == 0

    # Simulate handle moved
    item._handle_vertex_moved(index=1, new_pos=QPointF(120.0, 10.0))
    assert len(moved_coords) == 1
    assert moved_coords[0][1] == (120.0, 10.0)


def test_walkbox_vertex_handle_discrete_commit(qapp: object) -> None:
    """Verify handle invokes on_committed callback on mouse release when moved."""
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    committed: list[tuple[int, tuple[float, float], tuple[float, float]]] = []

    item = WalkboxGraphicsItem(
        vertices=[(0.0, 0.0), (100.0, 0.0), (100.0, 100.0)],
        on_vertices_changed=lambda _: None,
        on_vertex_committed=lambda idx, p_old, p_new: committed.append((idx, p_old, p_new)),
    )
    handle = item.handles[1]

    # Mouse press records drag start pos
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(100.0, 0.0))
    handle.mousePressEvent(press_event)
    assert handle._drag_start_pos == QPointF(100.0, 0.0)

    # Mouse move
    handle.setPos(QPointF(110.0, 5.0))
    assert len(committed) == 0

    # Mouse release triggers callback exactly once
    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    handle.mouseReleaseEvent(release_event)

    assert len(committed) == 1
    assert committed[0] == (1, (100.0, 0.0), (110.0, 5.0))


def test_walkbox_multi_vertex_drag_start_coordination(qapp: object) -> None:
    """Verify that clicking a selected vertex coordinates drag_start_pos across all selected sibling handles."""
    from PySide6.QtWidgets import QGraphicsScene, QGraphicsSceneMouseEvent

    scene = QGraphicsScene()
    item = WalkboxGraphicsItem(
        vertices=[(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)],
        on_vertices_changed=lambda _: None,
    )
    scene.addItem(item)

    item.setSelected(True)
    h0 = item.handles[0]
    h1 = item.handles[1]
    h2 = item.handles[2]

    # Select h0 and h1, leave h2 unselected
    h0.setSelected(True)
    h1.setSelected(True)
    assert h0.isSelected()
    assert h1.isSelected()
    assert not h2.isSelected()

    assert h0.drag_start_pos is None
    assert h1.drag_start_pos is None
    assert h2.drag_start_pos is None

    # Simulate mouse press on h0
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(h0.pos())
    h0.mousePressEvent(press_event)

    # Both selected handles (h0 and h1) must record their respective drag_start_pos concurrently
    assert h0.drag_start_pos == h0.pos()
    assert h1.drag_start_pos == h1.pos()
    # Unselected handle h2 must remain untouched
    assert h2.drag_start_pos is None
