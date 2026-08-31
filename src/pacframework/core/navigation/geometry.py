"""Geometry classes for point and polygon operations."""

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator


class Point(BaseModel):
    """A 2D coordinate representation with x and y as integers."""

    x: int = Field(description="X coordinate")
    y: int = Field(description="Y coordinate")

    def to_tuple(self) -> tuple[int, int]:
        """Convert the Point into a standard 2D integer tuple."""
        return (self.x, self.y)

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow parsing lists, tuples, or dicts into Point."""
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"x": int(data[0]), "y": int(data[1])}
        return data


class Polygon(BaseModel):
    """A 2D polygon defined by a sequence of Point vertices."""

    vertices: list[Point] = Field(description="Vertices defining the polygon")

    def inside(self, *, target_point: Point) -> bool:
        """Check if point lies within the polygon using ray-casting."""
        if not self.vertices or len(self.vertices) < 3:
            return True

        n = len(self.vertices)
        inside = False
        px, py = target_point.x, target_point.y
        p1x, p1y = self.vertices[0].x, self.vertices[0].y
        for i in range(1, n + 1):
            p2x, p2y = self.vertices[i % n].x, self.vertices[i % n].y
            if min(p1y, p2y) < py <= max(p1y, p2y) and px <= max(p1x, p2x):
                if p1y != p2y:
                    xinters = (py - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or px <= xinters:
                        inside = not inside
                elif p1x == p2x or px <= p1x:
                    inside = not inside
            p1x, p1y = p2x, p2y

        return inside

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow parsing lists of coordinates into Polygon."""
        if isinstance(data, list):
            return {"vertices": data}
        return data


class BoundingBox(BaseModel):
    """A 2D Bounding Box defined by bottom_left and top_right Points."""

    bottom_left: Point = Field(description="Bottom left Point of the bounding box")
    top_right: Point = Field(description="Top right Point of the bounding box")

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow parsing a list of two Point-like coordinates [[x1, y1], [x2, y2]] into a BoundingBox."""
        if isinstance(data, list) and len(data) == 2:
            return {"bottom_left": data[0], "top_right": data[1]}
        return data

    def to_obstacle_polygon(
        self,
        *,
        ground_pivot_y: float,
        depth_y: float = 6.0,
        width: float | None = None,
    ) -> Polygon:
        """Create a rectangular obstacle polygon at the ground baseline.

        Args:
            ground_pivot_y: Ground pivot Y coordinate.
            depth_y: Total vertical depth (+/- depth_y / 2.0).
            width: Optional custom width. If None, uses bounding box width.

        Returns:
            Polygon representing the obstacle ground footprint.
        """
        half_d = depth_y / 2.0
        if width is not None:
            center_x = (self.bottom_left.x + self.top_right.x) / 2.0
            half_w = width / 2.0
            x1 = round(center_x - half_w)
            x2 = round(center_x + half_w)
        else:
            x1, x2 = self.bottom_left.x, self.top_right.x
        y1 = round(ground_pivot_y - half_d)
        y2 = round(ground_pivot_y + half_d)
        return Polygon(
            vertices=[
                Point(x=x1, y=y1),
                Point(x=x2, y=y1),
                Point(x=x2, y=y2),
                Point(x=x1, y=y2),
            ]
        )


def create_ground_obstacle(
    *,
    center_x: float,
    ground_pivot_y: float,
    width: float,
    depth_y: float = 6.0,
) -> Polygon:
    """Create a rectangular obstacle polygon centered around (center_x, ground_pivot_y).

    Args:
        center_x: Center X coordinate.
        ground_pivot_y: Ground baseline Y coordinate.
        width: Total horizontal width.
        depth_y: Total vertical depth (+/- depth_y / 2.0).

    Returns:
        Polygon footprint of the obstacle.
    """
    half_w = width / 2.0
    half_d = depth_y / 2.0
    x1 = round(center_x - half_w)
    x2 = round(center_x + half_w)
    y1 = round(ground_pivot_y - half_d)
    y2 = round(ground_pivot_y + half_d)
    return Polygon(
        vertices=[
            Point(x=x1, y=y1),
            Point(x=x2, y=y1),
            Point(x=x2, y=y2),
            Point(x=x1, y=y2),
        ]
    )


@runtime_checkable
class Drawable(Protocol):
    """Protocol for objects that can be drawn and have a depth-sorting pivot on the ground."""

    def draw(self) -> None:
        """Render the object."""
        ...

    def get_ground_pivot(self) -> int:
        """Get the Y coordinate of the bottom/ground anchor for depth-sorting."""
        ...


@runtime_checkable
class Updatable(Protocol):
    """Protocol for scene elements that require update ticks."""

    def update(self, *, delta_time: float) -> None:
        """Advance animation or movement state."""
        ...
