"""Visibility graph construction, line-of-sight checking, and waypoint smoothing."""

from __future__ import annotations

import math
from collections.abc import Sequence

from pacframework.core.navigation.geometry import Point, Polygon


def closest_point_on_segment(
    *,
    pt: tuple[float, float],
    seg_start: tuple[float, float],
    seg_end: tuple[float, float],
) -> tuple[float, float]:
    """Find closest point on segment AB to point P.

    Args:
        pt: Point coordinate (px, py).
        seg_start: Segment start coordinate (ax, ay).
        seg_end: Segment end coordinate (bx, by).

    Returns:
        Closest coordinate on segment AB to point P.
    """
    px, py = pt
    ax, ay = seg_start
    bx, by = seg_end

    abx = bx - ax
    aby = by - ay
    apx = px - ax
    apy = py - ay

    ab2 = abx * abx + aby * aby
    if ab2 == 0:
        return (ax, ay)

    t = max(0.0, min(1.0, (apx * abx + apy * aby) / ab2))
    return (ax + t * abx, ay + t * aby)


def segments_intersect(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> bool:
    """Check if line segment p1-p2 strictly intersects line segment p3-p4.

    Args:
        p1: First point of segment 1.
        p2: Second point of segment 1.
        p3: First point of segment 2.
        p4: Second point of segment 2.

    Returns:
        True if segments strictly straddle and intersect, False otherwise.
    """

    def ccw(*, a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (c[1] - a[1]) * (b[0] - a[0]) - (c[0] - a[0]) * (b[1] - a[1])

    d1 = ccw(a=p3, b=p4, c=p1)
    d2 = ccw(a=p3, b=p4, c=p2)
    d3 = ccw(a=p1, b=p2, c=p3)
    d4 = ccw(a=p1, b=p2, c=p4)

    return bool(
        ((d1 > 1e-6 and d2 < -1e-6) or (d1 < -1e-6 and d2 > 1e-6))
        and ((d3 > 1e-6 and d4 < -1e-6) or (d3 < -1e-6 and d4 > 1e-6))
    )


def point_inside_polygon(*, px: float, py: float, vertices: Sequence[tuple[float, float]]) -> bool:
    """Ray-casting point-in-polygon check for float coordinates.

    Args:
        px: X coordinate.
        py: Y coordinate.
        vertices: Sequence of polygon vertices in order.

    Returns:
        True if coordinate is strictly or inclusively inside polygon, False otherwise.
    """
    if len(vertices) < 3:
        return True
    n = len(vertices)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = vertices[i]
        xj, yj = vertices[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def is_walkbox_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox_verts: Sequence[tuple[float, float]],
) -> bool:
    """Verify segment does not cross walkbox boundaries or exit non-convex walkbox.

    Args:
        p1: Start coordinate.
        p2: End coordinate.
        walkbox_verts: Sequence of walkbox boundary vertices.

    Returns:
        True if direct path stays strictly inside walkbox, False otherwise.
    """
    if len(walkbox_verts) < 3:
        return True
    n = len(walkbox_verts)
    for i in range(n):
        w1 = walkbox_verts[i]
        w2 = walkbox_verts[(i + 1) % n]
        if segments_intersect(p1=p1, p2=p2, p3=w1, p4=w2):
            return False

    for step in range(1, 20):
        t = step / 20.0
        sx = p1[0] + t * (p2[0] - p1[0])
        sy = p1[1] + t * (p2[1] - p1[1])
        if not point_inside_polygon(px=sx, py=sy, vertices=walkbox_verts):
            return False
    return True


def is_obstacles_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    obstacles: Sequence[Polygon],
) -> bool:
    """Verify segment does not collide with or penetrate obstacle polygons.

    Args:
        p1: Start coordinate.
        p2: End coordinate.
        obstacles: Sequence of obstacle polygons.

    Returns:
        True if direct path does not intersect or penetrate any obstacle, False otherwise.
    """
    for obs in obstacles:
        if not obs.vertices or len(obs.vertices) < 3:
            continue
        obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
        n_obs = len(obs_verts)

        for i in range(n_obs):
            o1 = obs_verts[i]
            o2 = obs_verts[(i + 1) % n_obs]
            if segments_intersect(p1=p1, p2=p2, p3=o1, p4=o2):
                return False

        for step in range(1, 20):
            t = step / 20.0
            sx = p1[0] + t * (p2[0] - p1[0])
            sy = p1[1] + t * (p2[1] - p1[1])
            if point_inside_polygon(px=sx, py=sy, vertices=obs_verts):
                return False
    return True


def is_line_of_sight_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float = 0.0,
) -> bool:
    """Determine if a direct straight line between p1 and p2 is walkable.

    Args:
        p1: Start coordinate.
        p2: End coordinate.
        walkbox: Optional walkbox polygon.
        obstacles: Sequence of obstacle polygons.
        character_radius: Clearance radius (reserved for clearance expansion).

    Returns:
        True if line of sight is clear and inside walkbox/outside obstacles, False otherwise.
    """
    walkbox_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox else []

    # If points are identical, check if point is inside walkbox and outside obstacles
    if math.hypot(p1[0] - p2[0], p1[1] - p2[1]) < 0.5:
        if walkbox_verts and not point_inside_polygon(px=p1[0], py=p1[1], vertices=walkbox_verts):
            return False
        for obs in obstacles:
            if obs.vertices and len(obs.vertices) >= 3:
                obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
                if point_inside_polygon(px=p1[0], py=p1[1], vertices=obs_verts):
                    return False
        return True

    if not is_walkbox_los_clear(p1=p1, p2=p2, walkbox_verts=walkbox_verts):
        return False

    return is_obstacles_los_clear(p1=p1, p2=p2, obstacles=obstacles)


def get_walkbox_nav_nodes(*, walkbox: Polygon, margin: float) -> list[tuple[float, float]]:
    """Generate corner candidate nodes from walkbox polygon with inward offsets.

    Args:
        walkbox: Walkbox polygon.
        margin: Clearance margin offset.

    Returns:
        List of generated coordinate nodes.
    """
    nodes: list[tuple[float, float]] = []
    wb_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices]
    for curr in wb_verts:
        nodes.append(curr)
        offsets = [
            (curr[0] + dx, curr[1] + dy)
            for dx in (-margin, 0.0, margin)
            for dy in (-margin, 0.0, margin)
            if not (dx == 0 and dy == 0)
        ]
        for cand in offsets:
            if point_inside_polygon(px=cand[0], py=cand[1], vertices=wb_verts):
                nodes.append(cand)
    return nodes


def get_obstacle_nav_nodes(
    *,
    obstacles: Sequence[Polygon],
    walkbox: Polygon | None,
    margin: float,
) -> list[tuple[float, float]]:
    """Generate bounding corner clearance candidate nodes from obstacles.

    Args:
        obstacles: Sequence of obstacle polygons.
        walkbox: Optional walkbox polygon.
        margin: Clearance margin offset.

    Returns:
        List of generated coordinate nodes outside obstacles.
    """
    nodes: list[tuple[float, float]] = []
    wb_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox and walkbox.vertices else None

    for obs in obstacles:
        if not obs.vertices or len(obs.vertices) < 3:
            continue
        obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
        min_x = min(v[0] for v in obs_verts) - margin
        max_x = max(v[0] for v in obs_verts) + margin
        min_y = min(v[1] for v in obs_verts) - margin
        max_y = max(v[1] for v in obs_verts) + margin

        corners = [
            (min_x, min_y),
            (max_x, min_y),
            (max_x, max_y),
            (min_x, max_y),
            (min_x, (min_y + max_y) / 2.0),
            (max_x, (min_y + max_y) / 2.0),
            ((min_x + max_x) / 2.0, min_y),
            ((min_x + max_x) / 2.0, max_y),
        ]
        for cx, cy in corners:
            if not wb_verts or point_inside_polygon(px=cx, py=cy, vertices=wb_verts):
                nodes.append((cx, cy))
    return nodes


def add_unique_nav_node(*, unique_nodes: list[tuple[float, float]], pt: tuple[float, float]) -> int:
    """Add a point to unique_nodes list if not already present, returning its index.

    Args:
        unique_nodes: List of unique coordinate nodes accumulated so far.
        pt: Point coordinate candidate.

    Returns:
        Index of the point in unique_nodes.
    """
    for idx, u in enumerate(unique_nodes):
        if math.hypot(pt[0] - u[0], pt[1] - u[1]) < 0.5:
            return idx
    unique_nodes.append(pt)
    return len(unique_nodes) - 1


def generate_nav_nodes(
    *,
    start: tuple[float, float],
    end: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    margin: float = 12.0,
) -> tuple[list[tuple[float, float]], int, int]:
    """Generate candidate waypoint nodes and return (nodes, start_idx, end_idx).

    Args:
        start: Start coordinate tuple.
        end: End coordinate tuple.
        walkbox: Optional walkbox polygon.
        obstacles: Sequence of obstacle polygons.
        margin: Clearance margin offset.

    Returns:
        Tuple containing list of candidate nodes, start node index, and end node index.
    """
    unique_nodes: list[tuple[float, float]] = []

    start_idx = add_unique_nav_node(unique_nodes=unique_nodes, pt=start)
    end_idx = add_unique_nav_node(unique_nodes=unique_nodes, pt=end)

    if walkbox and len(walkbox.vertices) >= 3:
        for n in get_walkbox_nav_nodes(walkbox=walkbox, margin=margin):
            add_unique_nav_node(unique_nodes=unique_nodes, pt=n)

    for n in get_obstacle_nav_nodes(obstacles=obstacles, walkbox=walkbox, margin=margin):
        add_unique_nav_node(unique_nodes=unique_nodes, pt=n)

    return unique_nodes, start_idx, end_idx


def build_visibility_graph(
    *,
    nodes: Sequence[tuple[float, float]],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> list[list[tuple[int, float]]]:
    """Construct adjacency list for visibility graph.

    Args:
        nodes: Sequence of candidate coordinates.
        walkbox: Optional walkbox polygon.
        obstacles: Sequence of obstacle polygons.
        character_radius: Clearance radius.

    Returns:
        Adjacency list where adj[i] is a list of (neighbor_idx, distance).
    """
    n_count = len(nodes)
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n_count)]
    for i in range(n_count):
        for j in range(i + 1, n_count):
            if is_line_of_sight_clear(
                p1=nodes[i], p2=nodes[j], walkbox=walkbox, obstacles=obstacles, character_radius=character_radius
            ):
                dist = math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1])
                adj[i].append((j, dist))
                adj[j].append((i, dist))
    return adj


def smooth_path(
    *,
    raw_path: Sequence[tuple[float, float]],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> list[Point]:
    """Apply line-of-sight ray-cast string pulling to simplify piecewise path waypoints.

    Args:
        raw_path: Sequence of raw waypoint coordinates.
        walkbox: Optional walkbox polygon.
        obstacles: Sequence of obstacle polygons.
        character_radius: Clearance radius.

    Returns:
        List of simplified Point waypoints.
    """
    smooth: list[tuple[float, float]] = [raw_path[0]]
    curr_p = 0
    while curr_p < len(raw_path) - 1:
        next_p = len(raw_path) - 1
        while next_p > curr_p + 1:
            if is_line_of_sight_clear(
                p1=raw_path[curr_p],
                p2=raw_path[next_p],
                walkbox=walkbox,
                obstacles=obstacles,
                character_radius=character_radius,
            ):
                break
            next_p -= 1
        smooth.append(raw_path[next_p])
        curr_p = next_p

    return [Point(x=round(pt[0]), y=round(pt[1])) for pt in smooth]
