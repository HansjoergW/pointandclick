"""Unit tests for HotspotGraphicsItem."""

from PySide6.QtCore import QPointF

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem


def test_hotspot_graphics_item_interaction(qapp: object) -> None:
    """Verify HotspotGraphicsItem properties and selection/movement callbacks."""
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    selected_ids: list[str] = []
    changed_coords: list[tuple[str, list[tuple[float, float]]]] = []

    item = HotspotGraphicsItem(
        hotspot_id="door_exit",
        name="Exit Door",
        polygon=[(10.0, 10.0), (50.0, 10.0), (50.0, 80.0), (10.0, 80.0)],
        on_selected=lambda h_id: selected_ids.append(h_id),
        on_polygon_changed=lambda h_id, coords: changed_coords.append((h_id, coords)),
    )

    assert item.hotspot_id == "door_exit"

    # Selection creates vertex handles
    item.setSelected(True)
    assert "door_exit" in selected_ids
    assert len(item._handles) == 4

    # Vertex movement callback
    item._handle_vertex_moved(index=0, new_pos=QPointF(12.0, 14.0))
    assert len(changed_coords) > 0
    assert changed_coords[-1][0] == "door_exit"
    assert changed_coords[-1][1][0] == (12.0, 14.0)

    # Whole-item drag interaction
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(10.0, 10.0))
    item.mousePressEvent(press_event)

    move_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move_event.setScenePos(QPointF(15.0, 15.0))  # delta: (+5, +5)
    item.mouseMoveEvent(move_event)

    assert item.pos().x() == 0.0
    assert item.pos().y() == 0.0
    assert changed_coords[-1][1][0] == (17.0, 19.0)  # 12+5, 14+5
