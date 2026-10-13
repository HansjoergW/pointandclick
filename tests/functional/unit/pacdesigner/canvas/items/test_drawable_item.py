"""Unit tests for DrawableGraphicsItem and child gizmos."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import (
    QGraphicsScene,
    QGraphicsSceneMouseEvent,
    QStyleOptionGraphicsItem,
)

from pacdesigner.canvas.items.drawable_item import DrawableGraphicsItem
from pacdesigner.canvas.items.gizmos.ground_pivot_gizmo import GroundPivotGizmo
from pacdesigner.canvas.items.gizmos.obstacle_gizmo import ObstacleGizmo


def test_ground_pivot_gizmo_rendering_and_interaction(qapp: object) -> None:
    """Verify GroundPivotGizmo properties, bounding rect, and position updates."""
    offset_changes: list[float] = []

    gizmo = GroundPivotGizmo(
        pivot_pos=QPointF(100.0, 150.0),
        base_pos=QPointF(100.0, 50.0),
        on_offset_changed=lambda dy: offset_changes.append(dy),
    )

    assert gizmo.pivot_pos.x() == 100.0
    assert gizmo.pivot_pos.y() == 150.0
    assert gizmo.zValue() == 50.0

    # Bounding rect contains both pivot and base
    rect = gizmo.boundingRect()
    assert rect.contains(QPointF(100.0, 150.0))
    assert rect.contains(QPointF(100.0, 50.0))

    # Update position
    gizmo.update_positions(pivot_pos=QPointF(120.0, 160.0), base_pos=QPointF(120.0, 80.0))
    assert gizmo.pivot_pos.x() == 120.0
    assert gizmo.pivot_pos.y() == 160.0

    # Drag interaction
    press = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press.setButton(Qt.MouseButton.LeftButton)
    press.setPos(QPointF(120.0, 160.0))
    gizmo.mousePressEvent(press)

    move = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move.setPos(QPointF(120.0, 175.0))
    gizmo.mouseMoveEvent(move)
    assert len(offset_changes) == 1
    assert offset_changes[0] == 15.0

    release = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    gizmo.mouseReleaseEvent(release)
    assert gizmo._drag_start_pos is None

    # Paint method coverage
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    opt = QStyleOptionGraphicsItem()
    gizmo.paint(painter, opt)
    painter.end()


def test_obstacle_gizmo_polygon_update(qapp: object) -> None:
    """Verify ObstacleGizmo polygon and visual styling."""
    poly = [(10.0, 10.0), (30.0, 10.0), (30.0, 20.0), (10.0, 20.0)]
    gizmo = ObstacleGizmo(polygon=poly)

    assert gizmo.zValue() == 15.0
    assert gizmo.polygon().count() == 4

    new_poly = [(0.0, 0.0), (50.0, 0.0), (50.0, 10.0), (0.0, 10.0)]
    gizmo.set_polygon(polygon=new_poly)
    assert gizmo.polygon().count() == 4


def test_drawable_graphics_item_lifecycle_and_drag(qapp: object) -> None:
    """Verify DrawableGraphicsItem creation, selection, gizmo updates, and mouse drag."""
    selected_ids: list[str] = []
    moved_calls: list[tuple[str, float, float]] = []
    committed_calls: list[tuple[str, float, float]] = []

    scene = QGraphicsScene()
    item = DrawableGraphicsItem(
        drawing_id="lantern_1",
        draw_type="static_img_object",
        rect=QRectF(100.0, 50.0, 40.0, 100.0),
        ground_pivot_pos=QPointF(120.0, 150.0),
        base_pos=QPointF(120.0, 150.0),
        blocks_movement=True,
        obstacle_polygon=[(100.0, 145.0), (140.0, 145.0), (140.0, 155.0), (100.0, 155.0)],
        on_selected=lambda d_id: selected_ids.append(d_id),
        on_moved=lambda d_id, dx, dy: moved_calls.append((d_id, dx, dy)),
        on_committed=lambda d_id, dx, dy: committed_calls.append((d_id, dx, dy)),
    )
    scene.addItem(item)

    assert item.drawing_id == "lantern_1"
    assert item.draw_type == "static_img_object"
    assert item.ground_pivot_gizmo is not None
    assert item.obstacle_gizmo is not None

    # Test selection
    item.setSelected(True)
    assert "lantern_1" in selected_ids

    # Drag simulation
    press = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press.setScenePos(QPointF(110.0, 60.0))
    press.setButton(Qt.MouseButton.LeftButton)
    item.mousePressEvent(press)

    move = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move.setScenePos(QPointF(120.0, 65.0))  # delta: (+10, +5)
    item.mouseMoveEvent(move)

    assert len(moved_calls) == 1
    assert moved_calls[0] == ("lantern_1", 10.0, 5.0)

    release = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    release.setScenePos(QPointF(120.0, 65.0))
    release.setButton(Qt.MouseButton.LeftButton)
    item.mouseReleaseEvent(release)

    assert len(committed_calls) == 1
    assert committed_calls[0] == ("lantern_1", 10.0, 5.0)

    # Geometry & gizmo update
    item.update_geometry_and_gizmos(
        rect=QRectF(110.0, 55.0, 40.0, 100.0),
        ground_pivot_pos=QPointF(130.0, 155.0),
        blocks_movement=False,
    )
    assert item.rect() == QRectF(110.0, 55.0, 40.0, 100.0)
    assert item.obstacle_gizmo is not None
    assert not item.obstacle_gizmo.isVisible()

    # Paint coverage
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    opt = QStyleOptionGraphicsItem()
    item.paint(painter, opt)
    item.setSelected(True)
    item.paint(painter, opt)
    painter.end()
