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
