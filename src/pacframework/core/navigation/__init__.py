"""Navigation Framework package."""

from pacframework.core.navigation.geometry import BoundingBox, Dimension, Direction, Point, Polygon
from pacframework.core.navigation.pathfinding import clamp_point_to_walkbox, find_path
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon

__all__ = [
    "BoundingBox",
    "Dimension",
    "Direction",
    "PixelBoundingBox",
    "PixelPoint",
    "PixelPolygon",
    "Point",
    "Polygon",
    "clamp_point_to_walkbox",
    "find_path",
]
