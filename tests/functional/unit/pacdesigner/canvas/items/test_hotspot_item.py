"""Unit tests for HotspotGraphicsItem."""

import pytest
from PySide6.QtCore import QPointF

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem


@pytest.mark.feature("F-DSN-CANVAS-004", hash="57576")
@pytest.mark.constraint("F-DSN-CANVAS-004-C-001", hash="6e254")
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


def test_hotspot_graphics_item_discrete_commit(qapp: object) -> None:
    """Verify HotspotGraphicsItem invokes commit callbacks on mouse release."""
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    committed_polygons: list[tuple[str, list[tuple[float, float]], list[tuple[float, float]]]] = []
    committed_vertices: list[tuple[str, int, tuple[float, float], tuple[float, float]]] = []

    initial_poly = [(10.0, 10.0), (50.0, 10.0), (50.0, 50.0)]
    item = HotspotGraphicsItem(
        hotspot_id="hs_test",
        polygon=initial_poly,
        on_selected=lambda _: None,
        on_polygon_changed=lambda _h, _p: None,
        on_polygon_committed=lambda h_id, p_old, p_new: committed_polygons.append((h_id, p_old, p_new)),
        on_vertex_committed=lambda h_id, idx, p_old, p_new: committed_vertices.append((h_id, idx, p_old, p_new)),
    )
    item.setSelected(True)

    # 1. Whole item translation commit
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(10.0, 10.0))
    item.mousePressEvent(press_event)

    move_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move_event.setScenePos(QPointF(20.0, 20.0))  # delta: (+10, +10)
    item.mouseMoveEvent(move_event)
    assert len(committed_polygons) == 0

    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    item.mouseReleaseEvent(release_event)

    assert len(committed_polygons) == 1
    assert committed_polygons[0][0] == "hs_test"
    assert committed_polygons[0][2][0] == (20.0, 20.0)

    # 2. Individual vertex handle commit
    handle = item._handles[0]
    h_press = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    h_press.setScenePos(QPointF(20.0, 20.0))
    handle.mousePressEvent(h_press)

    handle.setPos(QPointF(25.0, 25.0))
    h_release = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    handle.mouseReleaseEvent(h_release)

    assert len(committed_vertices) == 1
    assert committed_vertices[0] == ("hs_test", 0, (20.0, 20.0), (25.0, 25.0))


def test_hotspot_multi_vertex_drag_start_coordination(qapp: object) -> None:
    """Verify that clicking a selected vertex coordinates drag_start_pos across all selected sibling handles."""
    from PySide6.QtWidgets import QGraphicsScene, QGraphicsSceneMouseEvent

    scene = QGraphicsScene()
    item = HotspotGraphicsItem(
        hotspot_id="door",
        name="Door",
        polygon=[(0.0, 0.0), (50.0, 0.0), (50.0, 50.0), (0.0, 50.0)],
        on_selected=lambda _: None,
        on_polygon_changed=lambda *_: None,
    )
    scene.addItem(item)
    item.setSelected(True)  # Populates handles

    assert len(item.handles) == 4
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

    # Both selected handles must record drag_start_pos
    assert h0.drag_start_pos == h0.pos()
    assert h1.drag_start_pos == h1.pos()
    assert h2.drag_start_pos is None
