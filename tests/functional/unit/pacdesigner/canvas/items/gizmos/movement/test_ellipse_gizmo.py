"""Functional tests for EllipseGizmo and elliptical orbit manipulation."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsScene

from pacdesigner.canvas.items.gizmos.movement.ellipse_gizmo import EllipseGizmo
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.geometry import Point


@pytest.mark.constraint("F-DSN-CANVAS-006-C-002", hash="80271")
def test_ellipse_gizmo_builds_handles_and_maps_coordinates(qtbot) -> None:
    """Verify EllipseGizmo builds center, cardinal, and altitude handles with inverted-Y parity."""
    scene = QGraphicsScene()
    config = EllipseMovementConfig(
        center=Point(x=300.0, y=200.0),
        radius_x=120.0,
        radius_y=60.0,
        render_y_offset=40.0,
        render_y_offset_random=15.0,
    )
    gizmo = EllipseGizmo(
        drawing_id="bat",
        config=config,
        scene_height=800.0,
    )
    scene.addItem(gizmo.as_graphics_item())

    # Ground center: 800 - 200 = 600
    assert gizmo._handles["center"].pos() == QPointF(300.0, 600.0)

    # Flight center: (800 - 200) - 40 = 560
    assert gizmo._handles["altitude"].pos() == QPointF(300.0, 560.0)

    # Radius East: 300 + 120 = 420 on flight Y 560
    assert gizmo._handles["radius_east"].pos() == QPointF(420.0, 560.0)

    # Radius North: 560 - 60 = 500
    assert gizmo._handles["radius_north"].pos() == QPointF(300.0, 500.0)


def test_ellipse_handle_drag_and_commit(qtbot) -> None:
    """Verify dragging radius handle updates config and triggers commit callback."""
    commit_mock = MagicMock()
    config = EllipseMovementConfig(
        center=Point(x=200.0, y=150.0),
        radius_x=50.0,
        radius_y=30.0,
        render_y_offset=20.0,
    )
    gizmo = EllipseGizmo(
        drawing_id="bat_2",
        config=config,
        scene_height=600.0,
        on_geometry_commit=commit_mock,
    )
    scene = QGraphicsScene()
    scene.addItem(gizmo.as_graphics_item())

    # Flight center is at (200, (600 - 150) - 20) = (200, 430)
    # Drag east handle from x=250 to x=280 -> radius_x should become 80
    east_handle = gizmo._handles["radius_east"]
    east_handle.setPos(QPointF(280.0, 430.0))
    assert config.radius_x == pytest.approx(80.0)

    # Release and commit
    assert east_handle._on_committed is not None
    east_handle._on_committed("radius_east", QPointF(250.0, 430.0), QPointF(280.0, 430.0))
    commit_mock.assert_called_once()
    _, kwargs = commit_mock.call_args
    assert kwargs["drawing_id"] == "bat_2"
    assert kwargs["old_radius_x"] == pytest.approx(50.0)
    assert kwargs["new_radius_x"] == pytest.approx(80.0)


def test_ellipse_gizmo_translation(qtbot) -> None:
    """Verify translating trajectory updates center point."""
    config = EllipseMovementConfig(
        center=Point(x=100.0, y=100.0),
        radius_x=40.0,
        radius_y=20.0,
    )
    gizmo = EllipseGizmo(
        drawing_id="prop",
        config=config,
        scene_height=500.0,
    )
    gizmo.translate_trajectory(delta_x=30.0, delta_y=-10.0)

    assert config.center.x == 130.0
    assert config.center.y == 90.0


def test_ellipse_handle_event_acceptance(qtbot) -> None:
    """Verify EllipseHandleItem accepts left-click mouse press and release events."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    config = EllipseMovementConfig(
        center=Point(x=100.0, y=100.0),
        radius_x=40.0,
        radius_y=20.0,
    )
    gizmo = EllipseGizmo(
        drawing_id="bat",
        config=config,
        scene_height=500.0,
    )
    handle = gizmo._handles["center"]
    assert handle.acceptedMouseButtons() == Qt.MouseButton.LeftButton

    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setButton(Qt.MouseButton.LeftButton)
    press_event.ignore()
    handle.mousePressEvent(press_event)
    assert press_event.isAccepted()

    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    release_event.setButton(Qt.MouseButton.LeftButton)
    release_event.ignore()
    handle.mouseReleaseEvent(release_event)
    assert release_event.isAccepted()
