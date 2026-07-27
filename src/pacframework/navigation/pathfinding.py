"""Pathfinding — Polygon boundary validation and path calculation.

Responsibilities:
- Validate and calculate walkable path between start and end coordinates
- Clamp destination points to walkbox polygon boundaries when out-of-bounds
- Return path as a list of 2D waypoint tuples
"""


def point_in_polygon(x: float, y: float, polygon: list[list[float]]) -> bool:
    """Check if point (x, y) lies within a polygon using ray-casting.

    Args:
        x: X coordinate.
        y: Y coordinate.
        polygon: List of [x, y] vertex pairs defining the polygon.

    Returns:
        True if (x, y) is inside or on the boundary of the polygon.
    """
    if not polygon or len(polygon) < 3:
        return True

    n = len(polygon)
    inside = False
    p1x, p1y = polygon[0]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n]
        if min(p1y, p2y) < y <= max(p1y, p2y) and x <= max(p1x, p2x):
            if p1y != p2y:
                xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                if p1x == p2x or x <= xinters:
                    inside = not inside
            elif p1x == p2x or x <= p1x:
                inside = not inside
        p1x, p1y = p2x, p2y

    return inside


def _closest_point_on_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float]:
    """Find closest point on segment AB to point P."""
    abx = bx - ax
    aby = by - ay
    apx = px - ax
    apy = py - ay

    ab2 = abx * abx + aby * aby
    if ab2 == 0:
        return (ax, ay)

    t = max(0.0, min(1.0, (apx * abx + apy * aby) / ab2))
    return (ax + t * abx, ay + t * aby)


def clamp_point_to_walkbox(point: tuple[float, float], walkbox: list[list[float]]) -> tuple[float, float]:
    """Clamp a target point to the nearest boundary edge of a walkbox polygon if out of bounds.

    Args:
        point: Target (x, y) coordinate.
        walkbox: Polygon vertices.

    Returns:
        Clamped (x, y) coordinate within or on the boundary of the walkbox.
    """
    px, py = point
    if not walkbox or len(walkbox) < 3 or point_in_polygon(px, py, walkbox):
        return point

    closest_pt = (px, py)
    min_dist_sq = float("inf")
    n = len(walkbox)

    for i in range(n):
        ax, ay = walkbox[i]
        bx, by = walkbox[(i + 1) % n]
        cx, cy = _closest_point_on_segment(px, py, ax, ay, bx, by)
        dist_sq = (px - cx) ** 2 + (py - cy) ** 2
        if dist_sq < min_dist_sq:
            min_dist_sq = dist_sq
            closest_pt = (cx, cy)

    return closest_pt


def find_path(
    start: tuple[float, float],
    end: tuple[float, float],
    walkbox: list[list[float]] | None = None,
) -> list[tuple[float, float]]:
    """Find a walkable path from start to end within the walkbox polygon.

    Args:
        start: Starting position (x, y).
        end: Target position (x, y).
        walkbox: Optional walkable area polygon as list of [x, y] pairs.

    Returns:
        List of waypoints from start to target.
    """
    target = end
    if walkbox and len(walkbox) >= 3:
        target = clamp_point_to_walkbox(end, walkbox)

    return [start, target]
