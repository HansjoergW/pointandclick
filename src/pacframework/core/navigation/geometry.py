"""Geometry classes for point and polygon operations."""

import math
from enum import StrEnum
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator


class Direction(StrEnum):
    """Cardinal directions supported across navigation, scene entities, and rendering."""

    NORTH = "north"
    WEST = "west"
    SOUTH = "south"
    EAST = "east"

    @classmethod
    def from_str(cls, *, value: "str | Direction") -> "Direction":
        """Convert string name or alias ('up', 'left', 'down', 'right', 'north', etc.) to Direction.

        Args:
            value: Direction instance or string alias.

        Returns:
            The mapped Direction enum member.

        Raises:
            ValueError: If the string value cannot be mapped to a Direction.
        """
        if isinstance(value, cls):
            return value

        val = value.strip().lower()
        mapping = {
            "north": cls.NORTH,
            "up": cls.NORTH,
            "west": cls.WEST,
            "left": cls.WEST,
            "south": cls.SOUTH,
            "down": cls.SOUTH,
            "east": cls.EAST,
            "right": cls.EAST,
        }
        if val in mapping:
            return mapping[val]
        raise ValueError(f"Unknown direction string: '{value}'")

    @classmethod
    def from_angle(cls, *, angle_deg: float) -> "Direction":
        """Determine cardinal direction from angle in degrees [0, 360).

        Sectors (standard Cartesian angles where 0 deg is EAST, 90 deg is NORTH):
        - [45.0, 135.0)  -> NORTH
        - [135.0, 225.0) -> WEST
        - [225.0, 315.0) -> SOUTH
        - Otherwise      -> EAST

        Args:
            angle_deg: The angle in degrees.

        Returns:
            The calculated cardinal Direction.
        """
        normalized = angle_deg % 360.0
        if 45.0 <= normalized < 135.0:
            return cls.NORTH
        elif 135.0 <= normalized < 225.0:
            return cls.WEST
        elif 225.0 <= normalized < 315.0:
            return cls.SOUTH
        return cls.EAST

    @classmethod
    def from_radians(cls, *, angle_rad: float) -> "Direction":
        """Determine cardinal direction from angle in radians.

        Args:
            angle_rad: The angle in radians.

        Returns:
            The calculated cardinal Direction.
        """
        return cls.from_angle(angle_deg=math.degrees(angle_rad))

    def to_angle(self) -> float:
        """Get canonical angle in degrees (NORTH=90.0, WEST=180.0, SOUTH=270.0, EAST=0.0).

        Returns:
            The canonical angle in degrees.
        """
        angles = {
            self.NORTH: 90.0,
            self.WEST: 180.0,
            self.SOUTH: 270.0,
            self.EAST: 0.0,
        }
        return angles[self]

    def to_radians(self) -> float:
        """Get canonical angle in radians (NORTH=pi/2, WEST=pi, SOUTH=-pi/2 or 3pi/2, EAST=0.0).

        Returns:
            The canonical angle in radians.
        """
        angles = {
            self.NORTH: math.pi / 2,
            self.WEST: math.pi,
            self.SOUTH: -math.pi / 2,
            self.EAST: 0.0,
        }
        return angles[self]


class Point(BaseModel):
    """A 2D coordinate representation with x and y coordinates (supporting float and int)."""

    x: float = Field(default=0.0, description="X coordinate")
    y: float = Field(default=0.0, description="Y coordinate")

    def to_tuple(self) -> tuple[float, float]:
        """Convert the Point into a 2D float tuple.

        Returns:
            A tuple of (x, y) coordinates as floats.
        """
        return (self.x, self.y)

    def to_int_tuple(self) -> tuple[int, int]:
        """Convert the Point into a 2D integer tuple with rounding.

        Returns:
            A tuple of (x, y) coordinates as rounded integers.
        """
        return (round(self.x), round(self.y))

    def distance_to(self, *, other: "Point") -> float:
        """Calculate the Euclidean distance between this point and another point.

        Args:
            other: The other Point instance.

        Returns:
            The straight-line Euclidean distance as a float.
        """
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5

    def lerp(self, *, target: "Point", t: float) -> "Point":
        """Linearly interpolate between this point and target point by parameter t in [0.0, 1.0].

        Args:
            target: The destination Point to interpolate towards.
            t: The interpolation factor between 0.0 and 1.0.

        Returns:
            A new Point representing the interpolated position.
        """
        return Point(
            x=self.x + (target.x - self.x) * t,
            y=self.y + (target.y - self.y) * t,
        )

    def __add__(self, other: "Point") -> "Point":
        if isinstance(other, Point):
            return Point(x=self.x + other.x, y=self.y + other.y)
        return NotImplemented

    def __sub__(self, other: "Point") -> "Point":
        if isinstance(other, Point):
            return Point(x=self.x - other.x, y=self.y - other.y)
        return NotImplemented

    def scale(self, *, factor: float) -> "Point":
        """Scale the point coordinates by a scalar factor.

        Args:
            factor: The numeric scaling factor.

        Returns:
            A new Point with scaled coordinates.
        """
        return Point(x=self.x * factor, y=self.y * factor)

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow parsing lists, tuples, or dicts into Point."""
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"x": float(data[0]), "y": float(data[1])}
        return data


class Dimension(BaseModel):
    """A 2D size/extent representation with width and height."""

    width: float = Field(default=0.0, ge=0.0, description="Width extent")
    height: float = Field(default=0.0, ge=0.0, description="Height extent")

    @property
    def area(self) -> float:
        """Calculate the 2D surface area (width * height)."""
        return self.width * self.height

    @property
    def aspect_ratio(self) -> float:
        """Calculate the aspect ratio (width / height). Returns 0.0 if height is 0."""
        return self.width / self.height if self.height > 0.0 else 0.0

    def to_tuple(self) -> tuple[float, float]:
        """Convert the Dimension into a 2D float tuple (width, height).

        Returns:
            A tuple of (width, height) as floats.
        """
        return (self.width, self.height)

    def to_int_tuple(self) -> tuple[int, int]:
        """Convert the Dimension into a 2D integer tuple (width, height) with rounding.

        Returns:
            A tuple of (width, height) as rounded integers.
        """
        return (round(self.width), round(self.height))

    def scale(self, *, factor: float) -> "Dimension":
        """Scale width and height by a positive scalar factor.

        Args:
            factor: Positive scaling factor.

        Returns:
            A new Dimension scaled by factor.
        """
        return Dimension(width=self.width * factor, height=self.height * factor)

    @model_validator(mode="before")
    @classmethod
    def validate_before(cls, data: Any) -> Any:
        """Allow parsing lists, tuples, or dicts into Dimension."""
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"width": float(data[0]), "height": float(data[1])}
        return data


class Polygon(BaseModel):
    """A 2D polygon defined by a sequence of Point vertices."""

    vertices: list[Point] = Field(description="Vertices defining the polygon")

    def inside(self, *, target_point: Point) -> bool:
        """Check if point lies within the polygon using ray-casting.

        Args:
            target_point: The Point coordinate to test.

        Returns:
            True if the point lies inside or on the boundary of the polygon, False otherwise.
        """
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

    @property
    def width(self) -> float:
        """Calculate the horizontal width."""
        return abs(self.top_right.x - self.bottom_left.x)

    @property
    def height(self) -> float:
        """Calculate the vertical height."""
        return abs(self.top_right.y - self.bottom_left.y)

    @property
    def dimension(self) -> Dimension:
        """Return the Dimension object of this bounding box."""
        return Dimension(width=self.width, height=self.height)

    @property
    def center(self) -> Point:
        """Calculate the center point of the bounding box."""
        return Point(
            x=(self.bottom_left.x + self.top_right.x) / 2.0,
            y=(self.bottom_left.y + self.top_right.y) / 2.0,
        )

    def contains(self, *, point: Point) -> bool:
        """Check if a point is contained within the bounding box.

        Args:
            point: The Point coordinate to test.

        Returns:
            True if the point is inside the bounding box, False otherwise.
        """
        min_x = min(self.bottom_left.x, self.top_right.x)
        max_x = max(self.bottom_left.x, self.top_right.x)
        min_y = min(self.bottom_left.y, self.top_right.y)
        max_y = max(self.bottom_left.y, self.top_right.y)
        return min_x <= point.x <= max_x and min_y <= point.y <= max_y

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
        """Derive an obstacle footprint polygon from bounding box dimensions and ground offset.

        Args:
            ground_pivot_y: The base Y-coordinate anchor for obstacle generation.
            depth_y: Vertical thickness of the obstacle footprint polygon.
            width: Optional override for the horizontal width; defaults to bounding box width.

        Returns:
            A Polygon representing the 2D obstacle footprint.
        """
        eff_width = self.width if width is None else width
        center_x = self.center.x

        half_w = eff_width / 2.0
        min_x = center_x - half_w
        max_x = center_x + half_w
        min_y = ground_pivot_y - (depth_y / 2.0)
        max_y = ground_pivot_y + (depth_y / 2.0)

        return Polygon(
            vertices=[
                Point(x=min_x, y=min_y),
                Point(x=max_x, y=min_y),
                Point(x=max_x, y=max_y),
                Point(x=min_x, y=max_y),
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
        """Get the Y coordinate of the bottom/ground anchor for depth-sorting.

        Returns:
            The integer Y-coordinate pivot on the ground.
        """
        ...

    def ensure_entity(self) -> None:
        """Ensure the internal entity is instantiated and registered in SceneManager."""
        ...

    @property
    def position(self) -> Point | None:
        """Return position of the drawable or its associated entity."""
        ...


@runtime_checkable
class Updatable(Protocol):
    """Protocol for scene elements that require update ticks."""

    def update(self, *, delta_time: float) -> None:
        """Advance animation or movement state.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        ...


@runtime_checkable
class CameraControllerProtocol(Protocol):
    """Protocol for camera controllers tracking entities and zooming."""

    def set_target(self, *, target: Any) -> None:
        """Set tracking target.

        Args:
            target: Tracking target entity, Point, or None.
        """
        ...

    def zoom_to(self, *, target_zoom: float, duration: float = 1.0) -> None:
        """Interpolate zoom factor to target value.

        Args:
            target_zoom: Desired zoom factor.
            duration: Transition duration in seconds.
        """
        ...

    def reset_zoom(self, *, duration: float = 0.8) -> None:
        """Reset zoom factor to 1.0.

        Args:
            duration: Transition duration in seconds.
        """
        ...
