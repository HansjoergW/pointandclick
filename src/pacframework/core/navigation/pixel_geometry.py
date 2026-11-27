"""Discrete integer virtual-pixel geometry Value Objects for declarative scene authoring."""

from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from pacframework.core.navigation.geometry import BoundingBox, Dimension, Point, Polygon


class PixelPoint(BaseModel):
    """A discrete 2D coordinate Value Object (x: int, y: int) on the virtual-pixel grid."""

    x: int = Field(default=0, description="Discrete integer X coordinate in virtual pixels.")
    y: int = Field(default=0, description="Discrete integer Y coordinate in virtual pixels.")

    @field_validator("x", "y", mode="before")
    @classmethod
    def reject_bool(cls, value: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Reject boolean values from being coerced to integers."""
        if isinstance(value, bool):
            raise ValueError("Boolean values are not valid pixel coordinates.")
        return value

    def to_tuple(self) -> tuple[int, int]:
        """Convert the PixelPoint into a 2D integer tuple.

        Returns:
            A tuple of (x, y) integer coordinates.
        """
        return (self.x, self.y)

    def to_point(self) -> Point:
        """Convert this discrete PixelPoint to a continuous runtime Point.

        Returns:
            A Point with float coordinates matching (self.x, self.y).
        """
        return Point(x=float(self.x), y=float(self.y))

    @classmethod
    def from_point(cls, *, point: Point) -> "PixelPoint":
        """Snap a continuous Point to the nearest integer PixelPoint via rounding.

        Args:
            point: Continuous Point to snap.

        Returns:
            Rounded discrete PixelPoint.
        """
        return cls(x=round(point.x), y=round(point.y))

    def __add__(self, other: "PixelPoint") -> "PixelPoint":  # ruff: ignore[too-many-positional-arguments]
        if isinstance(other, PixelPoint):
            return PixelPoint(x=self.x + other.x, y=self.y + other.y)
        return NotImplemented

    def __sub__(self, other: "PixelPoint") -> "PixelPoint":  # ruff: ignore[too-many-positional-arguments]
        if isinstance(other, PixelPoint):
            return PixelPoint(x=self.x - other.x, y=self.y - other.y)
        return NotImplemented

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Allow parsing 2-element lists or tuples into PixelPoint without truncating floats."""
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"x": data[0], "y": data[1]}
        return data


class PixelPolygon(BaseModel):
    """A 2D polygon defined by a sequence of discrete PixelPoint vertices."""

    vertices: list[PixelPoint] = Field(description="Discrete integer vertices defining the polygon.")

    def to_polygon(self) -> Polygon:
        """Convert this discrete PixelPolygon to a continuous runtime Polygon.

        Returns:
            A float-backed Polygon for pathfinding and runtime geometry.
        """
        return Polygon(vertices=[v.to_point() for v in self.vertices])

    def to_tuples(self) -> list[tuple[int, int]]:
        """Return vertices as a list of (x, y) integer tuples.

        Returns:
            List of integer coordinate pairs.
        """
        return [v.to_tuple() for v in self.vertices]

    def inside(self, *, target_point: Point | PixelPoint) -> bool:
        """Check if a point lies within the polygon using ray-casting.

        Args:
            target_point: Continuous Point or discrete PixelPoint to test.

        Returns:
            True if the point lies inside or on the boundary of the polygon.
        """
        pt = target_point.to_point() if isinstance(target_point, PixelPoint) else target_point
        return self.to_polygon().inside(target_point=pt)

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Allow parsing lists of coordinate pairs into PixelPolygon."""
        if isinstance(data, list):
            return {"vertices": data}
        return data


class PixelBoundingBox(BaseModel):
    """A 2D axis-aligned bounding box defined by discrete bottom_left and top_right PixelPoints."""

    bottom_left: PixelPoint = Field(description="Bottom-left PixelPoint of the bounding box.")
    top_right: PixelPoint = Field(description="Top-right PixelPoint of the bounding box.")

    @property
    def width(self) -> int:
        """Calculate the horizontal width in virtual pixels."""
        return abs(self.top_right.x - self.bottom_left.x)

    @property
    def height(self) -> int:
        """Calculate the vertical height in virtual pixels."""
        return abs(self.top_right.y - self.bottom_left.y)

    @property
    def dimension(self) -> Dimension:
        """Return the Dimension object of this bounding box."""
        return Dimension(width=float(self.width), height=float(self.height))

    @property
    def center(self) -> Point:
        """Calculate the continuous center point of the bounding box."""
        return Point(
            x=(self.bottom_left.x + self.top_right.x) / 2.0,
            y=(self.bottom_left.y + self.top_right.y) / 2.0,
        )

    def to_bounding_box(self) -> BoundingBox:
        """Convert this discrete PixelBoundingBox to a continuous runtime BoundingBox.

        Returns:
            A float-backed BoundingBox.
        """
        return BoundingBox(
            bottom_left=self.bottom_left.to_point(),
            top_right=self.top_right.to_point(),
        )

    def contains(self, *, point: Point | PixelPoint) -> bool:
        """Check if a point is contained within the bounding box.

        Args:
            point: Continuous Point or discrete PixelPoint to test.

        Returns:
            True if the point is inside or on the boundary of the bounding box.
        """
        pt = point.to_point() if isinstance(point, PixelPoint) else point
        return self.to_bounding_box().contains(point=pt)

    def to_obstacle_polygon(
        self,
        *,
        ground_pivot_y: float,
        depth_y: float = 6.0,
        width: float | None = None,
    ) -> Polygon:
        """Derive a continuous obstacle footprint polygon from bounding box dimensions.

        Args:
            ground_pivot_y: Base Y-coordinate anchor for obstacle generation.
            depth_y: Vertical thickness of the obstacle footprint polygon.
            width: Optional override for horizontal width; defaults to bounding box width.

        Returns:
            A runtime Polygon representing the 2D obstacle footprint.
        """
        return self.to_bounding_box().to_obstacle_polygon(
            ground_pivot_y=ground_pivot_y,
            depth_y=depth_y,
            width=width,
        )

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:  # ruff: ignore[too-many-positional-arguments]
        """Allow parsing a list of two coordinate pairs [[x1, y1], [x2, y2]] into PixelBoundingBox."""
        if isinstance(data, list) and len(data) == 2:
            return {"bottom_left": data[0], "top_right": data[1]}
        return data


__all__ = ["PixelBoundingBox", "PixelPoint", "PixelPolygon"]
