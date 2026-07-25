"""Pathfinding — A* algorithm on walkbox polygons.

Responsibilities:
- Find shortest walkable path between two points within the walkbox
- Respect polygon boundaries
- Return path as list of waypoints
"""


def find_path(
    start: tuple[float, float],
    end: tuple[float, float],
    walkbox: list[list[float]],
) -> list[tuple[float, float]]:
    """Find a path from start to end within the walkbox polygon.

    For the MVP, this returns a simple direct path.
    Will be replaced with full A* on polygon vertices.

    Args:
        start: Starting position (x, y).
        end: Target position (x, y).
        walkbox: Walkable area polygon as list of [x, y] pairs.

    Returns:
        List of waypoints from start to end.
    """
    # TODO: Implement full A* pathfinding on walkbox polygon edges
    _ = walkbox  # suppress unused parameter warning until A* is implemented
    return [start, end]
