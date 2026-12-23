"""Visibility graph construction, line-of-sight checking, and waypoint smoothing."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache

from pacframework.core.navigation.geometry import Point, Polygon


@dataclass(frozen=True)
class StaticVisibilityGraph:
    """Cached static visibility graph for a fixed walkbox and obstacle configuration."""

    nodes: tuple[tuple[float, float], ...]
    adj: tuple[tuple[tuple[int, float], ...], ...]
    walkbox_verts: tuple[tuple[float, float], ...]
    obstacle_verts_list: tuple[tuple[tuple[float, float], ...], ...]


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


def _has_vertex_on_open_segment(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    verts: Sequence[tuple[float, float]],
) -> bool:
    """Return True if any polygon vertex lies strictly on the open segment (p1, p2)."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq <= 1e-12:
        return False
    tol = 1e-6 * math.sqrt(seg_len_sq)
    for vx, vy in verts:
        cross = abs((vx - p1[0]) * dy - (vy - p1[1]) * dx)
        if cross > tol:
            continue
        t = ((vx - p1[0]) * dx + (vy - p1[1]) * dy) / seg_len_sq
        if 1e-6 < t < 1.0 - 1e-6:
            return True
    return False


def _check_segment_polygon_boundary(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    verts: Sequence[tuple[float, float]],
    require_inside: bool,
) -> bool:
    """Verify segment does not cross or graze polygon boundaries and midpoint is valid."""
    n = len(verts)
    min_x = min(p1[0], p2[0]) - 1e-6
    max_x = max(p1[0], p2[0]) + 1e-6
    min_y = min(p1[1], p2[1]) - 1e-6
    max_y = max(p1[1], p2[1]) + 1e-6

    for i in range(n):
        w1 = verts[i]
        w2 = verts[(i + 1) % n]
        if max(w1[0], w2[0]) < min_x or min(w1[0], w2[0]) > max_x:
            continue
        if max(w1[1], w2[1]) < min_y or min(w1[1], w2[1]) > max_y:
            continue
        if segments_intersect(p1=p1, p2=p2, p3=w1, p4=w2):
            return False

    if _has_vertex_on_open_segment(p1=p1, p2=p2, verts=verts):
        return False

    mx = 0.5 * (p1[0] + p2[0])
    my = 0.5 * (p1[1] + p2[1])
    return point_inside_polygon(px=mx, py=my, vertices=verts) is require_inside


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
    return _check_segment_polygon_boundary(p1=p1, p2=p2, verts=walkbox_verts, require_inside=True)


def _is_obstacles_verts_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    obstacle_verts_list: Sequence[Sequence[tuple[float, float]]],
) -> bool:
    """Verify segment does not collide with or penetrate pre-extracted obstacle vertex sequences."""
    for obs_verts in obstacle_verts_list:
        if len(obs_verts) < 3:
            continue
        if not _check_segment_polygon_boundary(p1=p1, p2=p2, verts=obs_verts, require_inside=False):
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
    obs_verts_list = [
        [(float(v.x), float(v.y)) for v in obs.vertices] for obs in obstacles if obs.vertices and len(obs.vertices) >= 3
    ]
    return _is_obstacles_verts_los_clear(p1=p1, p2=p2, obstacle_verts_list=obs_verts_list)


def _is_los_clear_preextracted(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox_verts: Sequence[tuple[float, float]],
    obstacle_verts_list: Sequence[Sequence[tuple[float, float]]],
) -> bool:
    """Fast line-of-sight check operating directly on pre-extracted polygon vertex sequences."""
    if math.hypot(p1[0] - p2[0], p1[1] - p2[1]) < 0.5:
        if walkbox_verts and not point_inside_polygon(px=p1[0], py=p1[1], vertices=walkbox_verts):
            return False
        return all(
            not point_inside_polygon(px=p1[0], py=p1[1], vertices=obs_verts)
            for obs_verts in obstacle_verts_list
            if len(obs_verts) >= 3
        )

    if not is_walkbox_los_clear(p1=p1, p2=p2, walkbox_verts=walkbox_verts):
        return False
    return _is_obstacles_verts_los_clear(p1=p1, p2=p2, obstacle_verts_list=obstacle_verts_list)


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
    _ = character_radius
    walkbox_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox else []
    obs_verts_list = [
        [(float(v.x), float(v.y)) for v in obs.vertices] for obs in obstacles if obs.vertices and len(obs.vertices) >= 3
    ]
    return _is_los_clear_preextracted(
        p1=p1,
        p2=p2,
        walkbox_verts=walkbox_verts,
        obstacle_verts_list=obs_verts_list,
    )


def _polygon_is_ccw(*, verts: Sequence[tuple[float, float]]) -> bool:
    """Return True if polygon vertices are ordered counter-clockwise (positive signed area)."""
    n = len(verts)
    area2 = 0.0
    for i in range(n):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % n]
        area2 += x1 * y2 - x2 * y1
    return area2 >= 0.0


def _compute_inward_bisector(
    *,
    prev_v: tuple[float, float],
    curr_v: tuple[float, float],
    next_v: tuple[float, float],
    is_ccw: bool,
) -> tuple[float, float] | None:
    """Compute normalized inward bisector vector at a reflex polygon vertex."""
    e1x, e1y = curr_v[0] - prev_v[0], curr_v[1] - prev_v[1]
    e2x, e2y = next_v[0] - curr_v[0], next_v[1] - curr_v[1]
    len1 = math.hypot(e1x, e1y)
    len2 = math.hypot(e2x, e2y)
    if len1 <= 1e-9 or len2 <= 1e-9:
        return None

    # Unit vectors pointing away from curr_v along adjacent edges
    u1x, u1y = -e1x / len1, -e1y / len1
    u2x, u2y = e2x / len2, e2y / len2
    # At a reflex vertex, -(u1 + u2) points strictly into the polygon interior
    bx, by = -(u1x + u2x), -(u1y + u2y)
    b_len = math.hypot(bx, by)
    if b_len <= 1e-6:
        # Nearly 180-degree corner fallback: inward normal of edge e1
        return (-e1y / len1, e1x / len1) if is_ccw else (e1y / len1, -e1x / len1)
    return (bx / b_len, by / b_len)


def _get_walkbox_nav_nodes_from_verts(
    *,
    wb_verts: Sequence[tuple[float, float]],
    margin: float,
) -> list[tuple[float, float]]:
    """Generate inward-offset navigation nodes at reflex vertices of a walkbox vertex sequence."""
    n = len(wb_verts)
    if n < 3:
        return []

    is_ccw = _polygon_is_ccw(verts=wb_verts)
    fallback_dists = (margin, margin * 0.5, margin * 0.25, 2.0, 1.5, 1.0)
    nodes: list[tuple[float, float]] = []

    for i in range(n):
        prev_v = wb_verts[(i - 1) % n]
        curr_v = wb_verts[i]
        next_v = wb_verts[(i + 1) % n]
        cross = (curr_v[0] - prev_v[0]) * (next_v[1] - curr_v[1]) - (curr_v[1] - prev_v[1]) * (next_v[0] - curr_v[0])
        is_reflex = (cross < -1e-6) if is_ccw else (cross > 1e-6)
        if not is_reflex:
            continue

        bisector = _compute_inward_bisector(prev_v=prev_v, curr_v=curr_v, next_v=next_v, is_ccw=is_ccw)
        if bisector is None:
            continue

        for dist in fallback_dists:
            if dist <= 0.0:
                continue
            cand = (curr_v[0] + bisector[0] * dist, curr_v[1] + bisector[1] * dist)
            if point_inside_polygon(px=cand[0], py=cand[1], vertices=wb_verts):
                nodes.append(cand)
                break
    return nodes


def get_walkbox_nav_nodes(*, walkbox: Polygon, margin: float) -> list[tuple[float, float]]:
    """Generate inward-offset corner candidate nodes at reflex vertices of a walkbox polygon.

    Args:
        walkbox: Walkbox polygon.
        margin: Clearance margin offset.

    Returns:
        List of generated interior coordinate nodes around reflex walkbox corners.
    """
    wb_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices]
    return _get_walkbox_nav_nodes_from_verts(wb_verts=wb_verts, margin=margin)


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
    wb_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox and walkbox.vertices else []
    obs_verts_list = [
        [(float(v.x), float(v.y)) for v in obs.vertices] for obs in obstacles if obs.vertices and len(obs.vertices) >= 3
    ]
    return _get_obstacle_nav_nodes_from_verts(
        obstacle_verts_list=obs_verts_list,
        wb_verts=wb_verts,
        margin=margin,
    )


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


def _build_visibility_adj_fast(
    *,
    nodes: Sequence[tuple[float, float]],
    walkbox_verts: Sequence[tuple[float, float]],
    obstacle_verts_list: Sequence[Sequence[tuple[float, float]]],
) -> list[list[tuple[int, float]]]:
    """Construct adjacency list using pre-extracted polygon vertex sequences."""
    n_count = len(nodes)
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n_count)]
    for i in range(n_count):
        ni = nodes[i]
        for j in range(i + 1, n_count):
            nj = nodes[j]
            if _is_los_clear_preextracted(
                p1=ni,
                p2=nj,
                walkbox_verts=walkbox_verts,
                obstacle_verts_list=obstacle_verts_list,
            ):
                dist = math.hypot(ni[0] - nj[0], ni[1] - nj[1])
                adj[i].append((j, dist))
                adj[j].append((i, dist))
    return adj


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
    _ = character_radius
    walkbox_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox else []
    obs_verts_list = [
        [(float(v.x), float(v.y)) for v in obs.vertices] for obs in obstacles if obs.vertices and len(obs.vertices) >= 3
    ]
    return _build_visibility_adj_fast(
        nodes=nodes,
        walkbox_verts=walkbox_verts,
        obstacle_verts_list=obs_verts_list,
    )


def _get_obstacle_nav_nodes_from_verts(
    *,
    obstacle_verts_list: Sequence[Sequence[tuple[float, float]]],
    wb_verts: Sequence[tuple[float, float]],
    margin: float,
) -> list[tuple[float, float]]:
    """Generate clearance corner candidate nodes from pre-extracted obstacle vertices."""
    nodes: list[tuple[float, float]] = []
    for obs_verts in obstacle_verts_list:
        if len(obs_verts) < 3:
            continue
        min_x = min(v[0] for v in obs_verts) - margin
        max_x = max(v[0] for v in obs_verts) + margin
        min_y = min(v[1] for v in obs_verts) - margin
        max_y = max(v[1] for v in obs_verts) + margin

        corners = (
            (min_x, min_y),
            (max_x, min_y),
            (max_x, max_y),
            (min_x, max_y),
            (min_x, (min_y + max_y) / 2.0),
            (max_x, (min_y + max_y) / 2.0),
            ((min_x + max_x) / 2.0, min_y),
            ((min_x + max_x) / 2.0, max_y),
        )
        for cx, cy in corners:
            if not wb_verts or point_inside_polygon(px=cx, py=cy, vertices=wb_verts):
                nodes.append((cx, cy))
    return nodes


@lru_cache(maxsize=32)
def _build_static_visibility_graph_cached(
    *,
    walkbox_verts: tuple[tuple[float, float], ...],
    obstacle_verts_list: tuple[tuple[tuple[float, float], ...], ...],
    character_radius: float,
) -> StaticVisibilityGraph:
    """Build and cache the static visibility graph for immutable scene geometry tuples."""
    unique_nodes: list[tuple[float, float]] = []
    if len(walkbox_verts) >= 3:
        for pt in _get_walkbox_nav_nodes_from_verts(wb_verts=walkbox_verts, margin=character_radius):
            add_unique_nav_node(unique_nodes=unique_nodes, pt=pt)

    for pt in _get_obstacle_nav_nodes_from_verts(
        obstacle_verts_list=obstacle_verts_list,
        wb_verts=walkbox_verts,
        margin=character_radius,
    ):
        add_unique_nav_node(unique_nodes=unique_nodes, pt=pt)

    adj = _build_visibility_adj_fast(
        nodes=unique_nodes,
        walkbox_verts=walkbox_verts,
        obstacle_verts_list=obstacle_verts_list,
    )
    return StaticVisibilityGraph(
        nodes=tuple(unique_nodes),
        adj=tuple(tuple(neighbors) for neighbors in adj),
        walkbox_verts=walkbox_verts,
        obstacle_verts_list=obstacle_verts_list,
    )


def clear_visibility_graph_cache() -> None:
    """Clear the cached static visibility graphs (useful in benchmarks and tests)."""
    _build_static_visibility_graph_cached.cache_clear()


def get_or_build_static_visibility_graph(
    *,
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> StaticVisibilityGraph:
    """Retrieve or build the cached static visibility graph for a scene's geometry.

    Args:
        walkbox: Optional walkbox polygon.
        obstacles: Sequence of obstacle polygons.
        character_radius: Clearance radius used for navigation node offsets.

    Returns:
        Cached StaticVisibilityGraph containing static nodes and adjacency lists.
    """
    wb_verts = tuple((float(v.x), float(v.y)) for v in walkbox.vertices) if walkbox else ()
    obs_verts_list = tuple(
        tuple((float(v.x), float(v.y)) for v in obs.vertices)
        for obs in obstacles
        if obs.vertices and len(obs.vertices) >= 3
    )
    return _build_static_visibility_graph_cached(
        walkbox_verts=wb_verts,
        obstacle_verts_list=obs_verts_list,
        character_radius=float(character_radius),
    )


def connect_dynamic_endpoints(
    *,
    static_graph: StaticVisibilityGraph,
    start: tuple[float, float],
    end: tuple[float, float],
) -> tuple[list[tuple[float, float]], list[list[tuple[int, float]]], int, int]:
    """Attach dynamic start and end endpoints to a cached static visibility graph in O(N).

    Args:
        static_graph: Precomputed StaticVisibilityGraph for the scene.
        start: Start coordinate tuple.
        end: End coordinate tuple.

    Returns:
        Tuple of (nodes, adj, start_idx, end_idx) ready for A* search.
    """
    nodes = list(static_graph.nodes)
    adj: list[list[tuple[int, float]]] = [list(neighbors) for neighbors in static_graph.adj]

    def _attach_endpoint(*, pt: tuple[float, float]) -> int:
        prev_len = len(nodes)
        idx = add_unique_nav_node(unique_nodes=nodes, pt=pt)
        if len(nodes) == prev_len:
            return idx
        adj.append([])
        for other_idx in range(prev_len):
            other_pt = nodes[other_idx]
            if _is_los_clear_preextracted(
                p1=pt,
                p2=other_pt,
                walkbox_verts=static_graph.walkbox_verts,
                obstacle_verts_list=static_graph.obstacle_verts_list,
            ):
                dist = math.hypot(pt[0] - other_pt[0], pt[1] - other_pt[1])
                adj[idx].append((other_idx, dist))
                adj[other_idx].append((idx, dist))
        return idx

    start_idx = _attach_endpoint(pt=start)
    end_idx = _attach_endpoint(pt=end)
    return nodes, adj, start_idx, end_idx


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
