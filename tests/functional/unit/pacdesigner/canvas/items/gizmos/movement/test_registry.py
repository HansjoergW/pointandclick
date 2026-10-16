"""Functional tests for MovementGizmoRegistry and DefaultSpawnGizmo fallback."""

import pytest
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsItem, QGraphicsScene

from pacdesigner.canvas.items.gizmos.movement.default_spawn_gizmo import DefaultSpawnGizmo
from pacdesigner.canvas.items.gizmos.movement.protocol import MovementGizmoProtocol
from pacdesigner.canvas.items.gizmos.movement.registry import MovementGizmoRegistry
from pacframework.core.navigation.controllers.destination import DestinationMovementConfig
from pacframework.core.navigation.geometry import Point


class DummyGizmo(QGraphicsItem):
    """Dummy gizmo for custom factory test."""

    def __init__(
        self, *, drawing_id: str, config: object, scene_height: float, parent: QGraphicsItem | None = None
    ) -> None:
        super().__init__(parent)
        self.drawing_id = drawing_id

    def update_geometry(self) -> None:
        pass

    def set_selected(self, *, selected: bool) -> None:
        pass

    def set_ghost_visible(self, *, visible: bool) -> None:
        pass

    def translate_trajectory(self, *, delta_x: float, delta_y: float) -> None:
        pass

    def as_graphics_item(self) -> QGraphicsItem:
        return self

    def boundingRect(self):
        from PySide6.QtCore import QRectF

        return QRectF(0, 0, 10, 10)

    def paint(self, painter, option, widget=None):
        pass


def test_registry_fallback_to_default_spawn(qtbot) -> None:
    """Verify unmapped movement configuration falls back to DefaultSpawnGizmo."""
    registry = MovementGizmoRegistry()
    config = DestinationMovementConfig(target=Point(x=100.0, y=150.0))

    gizmo = registry.create_gizmo(
        drawing_id="dummy_drawing",
        config=config,
        scene_height=800.0,
    )

    assert isinstance(gizmo, DefaultSpawnGizmo)
    assert isinstance(gizmo, MovementGizmoProtocol)
    assert gizmo.drawing_id == "dummy_drawing"
    # Inverted Y: 800 - 150 = 650
    assert gizmo._spawn_pos_qt == QPointF(100.0, 650.0)


def test_registry_custom_factory_registration(qtbot) -> None:
    """Verify registering a custom factory resolves correctly."""
    registry = MovementGizmoRegistry()
    registry.register(movement_type="destination", factory=DummyGizmo)

    config = DestinationMovementConfig(target=Point(x=50.0, y=50.0))
    gizmo = registry.create_gizmo(
        drawing_id="custom_drawing",
        config=config,
        scene_height=600.0,
    )

    assert isinstance(gizmo, DummyGizmo)
    assert gizmo.drawing_id == "custom_drawing"

    registry.unregister(movement_type="destination")
    fallback_gizmo = registry.create_gizmo(
        drawing_id="custom_drawing",
        config=config,
        scene_height=600.0,
    )
    assert isinstance(fallback_gizmo, DefaultSpawnGizmo)


def test_default_spawn_gizmo_rendering_and_visibility(qtbot) -> None:
    """Verify DefaultSpawnGizmo scene attachment, bounding rect, and visibility toggles."""
    scene = QGraphicsScene()
    config = DestinationMovementConfig(target=Point(x=200.0, y=300.0))
    gizmo = DefaultSpawnGizmo(
        drawing_id="entity_1",
        config=config,
        scene_height=1000.0,
    )
    scene.addItem(gizmo.as_graphics_item())

    assert gizmo.isVisible() is True
    rect = gizmo.boundingRect()
    assert rect.center().x() == pytest.approx(200.0)
    assert rect.center().y() == pytest.approx(700.0)  # 1000 - 300

    gizmo.set_selected(selected=False)
    assert gizmo.isVisible() is False

    gizmo.set_ghost_visible(visible=True)
    assert gizmo.isVisible() is True

    # Test paint and translate
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtWidgets import QStyleOptionGraphicsItem

    image = QImage(100, 100, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    gizmo.paint(painter, QStyleOptionGraphicsItem(), None)
    gizmo.set_selected(selected=True)
    gizmo.paint(painter, QStyleOptionGraphicsItem(), None)
    painter.end()

    gizmo.translate_trajectory(delta_x=10.0, delta_y=10.0)
