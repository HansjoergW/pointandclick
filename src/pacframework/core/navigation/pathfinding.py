from pacframework.core.navigation.geometry import Point, Polygon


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


def clamp_point_to_walkbox(point: Point, walkbox: Polygon) -> Point:
    """Clamp a target point to the nearest boundary edge of a walkbox polygon if out of bounds.

    Args:
        point: Target coordinate.
        walkbox: Polygon vertices.

    Returns:
        Clamped Point within or on the boundary of the walkbox.
    """
    if walkbox.inside(point):
        return point

    px, py = float(point.x), float(point.y)
    closest_pt = (px, py)
    min_dist_sq = float("inf")
    n = len(walkbox.vertices)

    for i in range(n):
        ax, ay = float(walkbox.vertices[i].x), float(walkbox.vertices[i].y)
        bx, by = float(walkbox.vertices[(i + 1) % n].x), float(walkbox.vertices[(i + 1) % n].y)
        cx, cy = _closest_point_on_segment(px, py, ax, ay, bx, by)
        dist_sq = (px - cx) ** 2 + (py - cy) ** 2
        if dist_sq < min_dist_sq:
            min_dist_sq = dist_sq
            closest_pt = (cx, cy)

    return Point(x=int(closest_pt[0]), y=int(closest_pt[1]))


def find_path(
    start: Point,
    end: Point,
    walkbox: Polygon | None = None,
) -> list[Point]:
    """Find a walkable path from start to end within the walkbox polygon.

    Args:
        start: Starting position.
        end: Target position.
        walkbox: Optional walkable area polygon.

    Returns:
        List of waypoints from start to target.
    """
    target = end
    if walkbox and len(walkbox.vertices) >= 3:
        target = clamp_point_to_walkbox(end, walkbox)

    return [start, target]
