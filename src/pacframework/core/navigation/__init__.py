"""Navigation Framework package."""

from pacframework.core.navigation.geometry import BoundingBox, Dimension, Direction, Point, Polygon
from pacframework.core.navigation.pathfinding import clamp_point_to_walkbox, find_path
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.navigation.walkbox_graph import (
    WalkboxConnection,
    clamp_point_to_walkboxes,
    find_connected_component_indices,
    find_walkbox_connections,
)

__all__ = [
    "BoundingBox",
    "Dimension",
    "Direction",
    "PixelBoundingBox",
    "PixelPoint",
    "PixelPolygon",
    "Point",
    "Polygon",
    "WalkboxConnection",
    "clamp_point_to_walkbox",
    "clamp_point_to_walkboxes",
    "find_connected_component_indices",
    "find_path",
    "find_walkbox_connections",
]
