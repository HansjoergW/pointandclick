"""Unit tests for WalkboxGraphicsItem and VertexHandleItem."""

from PySide6.QtCore import QPointF

from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem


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
