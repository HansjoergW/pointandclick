"""Geometry classes for point and polygon operations."""

from typing import Any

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
