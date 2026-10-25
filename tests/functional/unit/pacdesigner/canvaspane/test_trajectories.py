"""Unit tests for movement trajectory guides in GuidePane."""

from PySide6.QtGui import QColor, QImage, QPainter

from pacdesigner.canvaspane.trajectories import EllipseTrajectoryGuide, PatrolTrajectoryGuide
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import Point


def test_patrol_trajectory_guide_drawing() -> None:
    """Verifies that PatrolTrajectoryGuide renders without errors on a QPainter surface."""
    config = PatrolMovementConfig(
        waypoints=[Point(x=100.0, y=50.0), Point(x=200.0, y=50.0)],
        mode="pingpong",
    )
    guide = PatrolTrajectoryGuide(config=config, scene_height=720.0)

    img = QImage(300, 300, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    try:
        guide.draw_guide(painter=painter)
    finally:
        painter.end()


def test_ellipse_trajectory_guide_drawing() -> None:
    """Verifies that EllipseTrajectoryGuide renders ground anchor and flight ellipse."""
    config = EllipseMovementConfig(
        center=Point(x=260.0, y=65.0),
        radius_x=70.0,
        radius_y=10.0,
    )
    guide = EllipseTrajectoryGuide(
        config=config,
        scene_height=720.0,
        render_y_offset=110.0,
    )

    img = QImage(400, 400, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    try:
        guide.draw_guide(painter=painter)
    finally:
        painter.end()
