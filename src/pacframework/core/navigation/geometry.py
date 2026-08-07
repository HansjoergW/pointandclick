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

    def inside(self, point: Point) -> bool:
        """Check if point lies within the polygon using ray-casting."""
        if not self.vertices or len(self.vertices) < 3:
            return True

        n = len(self.vertices)
        inside = False
        px, py = point.x, point.y
        p1x, p1y = self.vertices[0].x, self.vertices[0].y
        for i in range(n + 1):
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

    def update(self, delta_time: float) -> None:
        """Advance animation or movement state."""
        ...
