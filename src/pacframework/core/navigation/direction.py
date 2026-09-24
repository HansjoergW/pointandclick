"""Direction representation and angle calculation for scene navigation and character orientation."""

import math
from enum import StrEnum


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
