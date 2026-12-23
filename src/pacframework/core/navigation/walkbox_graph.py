"""Multi-walkbox connectivity graph, clamping, union LOS, and composite visibility graph."""

import math
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.visibility_graph import (
    add_unique_nav_node,
    closest_point_on_segment,
    get_obstacle_nav_nodes,
    get_walkbox_nav_nodes,
    is_obstacles_los_clear,
    point_inside_polygon,
)

_EPS = 1e-6


@dataclass(frozen=True)
class WalkboxConnection:
    """Geometric connection between two overlapping or edge-touching walkboxes."""

    index_a: int
    index_b: int
    shared_edges: tuple[tuple[Point, Point], ...]
    overlap_polygon: tuple[Point, ...]
    intersection_points: tuple[Point, ...]


@dataclass(frozen=True)
class CompositeVisibilityGraph:
    """Cached composite visibility graph for a connected set of walkboxes and obstacles."""

    nodes: tuple[tuple[float, float], ...]
    adj: tuple[tuple[tuple[int, float], ...], ...]
    walkbox_verts_list: tuple[tuple[tuple[float, float], ...], ...]
    obstacle_verts_list: tuple[tuple[tuple[float, float], ...], ...]


def _extract_verts(*, polygon: Polygon) -> tuple[tuple[float, float], ...]:
    """Extract float vertex tuples from a Polygon."""
    return tuple((float(v.x), float(v.y)) for v in polygon.vertices)


def _point_on_segment(*, pt: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> bool:
    """Return True if pt lies on closed segment AB within tolerance."""
    cx, cy = closest_point_on_segment(pt=pt, seg_start=a, seg_end=b)
    return math.hypot(pt[0] - cx, pt[1] - cy) <= 1e-4


def _point_in_or_on_verts(*, pt: tuple[float, float], verts: Sequence[tuple[float, float]]) -> bool:
    """Return True if pt lies inside or on the boundary of polygon verts."""
    n = len(verts)
    if n < 3:
        return False
    for i in range(n):
        if _point_on_segment(pt=pt, a=verts[i], b=verts[(i + 1) % n]):
            return True
    return point_inside_polygon(px=pt[0], py=pt[1], vertices=verts)


def _point_strictly_inside_verts(*, pt: tuple[float, float], verts: Sequence[tuple[float, float]]) -> bool:
    """Return True if pt lies strictly inside polygon verts (not on its boundary)."""
    n = len(verts)
    if n < 3:
        return False
    for i in range(n):
        if _point_on_segment(pt=pt, a=verts[i], b=verts[(i + 1) % n]):
            return False
    return point_inside_polygon(px=pt[0], py=pt[1], vertices=verts)


def _segment_intersection_param(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    q1: tuple[float, float],
    q2: tuple[float, float],
) -> tuple[float, float] | None:
    """Return (t, u) parameters in [0, 1] where non-parallel segments p1-p2 and q1-q2 intersect."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ex, ey = q2[0] - q1[0], q2[1] - q1[1]
    denom = dx * ey - dy * ex
    if abs(denom) <= 1e-9:
        return None
    rx, ry = q1[0] - p1[0], q1[1] - p1[1]
    t = (rx * ey - ry * ex) / denom
    u = (rx * dy - ry * dx) / denom
    if -_EPS <= t <= 1.0 + _EPS and -_EPS <= u <= 1.0 + _EPS:
        return (max(0.0, min(1.0, t)), max(0.0, min(1.0, u)))
    return None


def _collinear_overlap_segment(
    *,
    a1: tuple[float, float],
    a2: tuple[float, float],
    b1: tuple[float, float],
    b2: tuple[float, float],
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Return positive-length overlapping sub-segment if AB and CD are collinear and overlap."""
    dx, dy = a2[0] - a1[0], a2[1] - a1[1]
    len_sq = dx * dx + dy * dy
    if len_sq <= 1e-9:
        return None
    seg_len = math.sqrt(len_sq)
    # Distance from b1 and b2 to infinite line a1-a2
    dist_b1 = abs((b1[0] - a1[0]) * dy - (b1[1] - a1[1]) * dx) / seg_len
    dist_b2 = abs((b2[0] - a1[0]) * dy - (b2[1] - a1[1]) * dx) / seg_len
    if dist_b1 > 1e-3 or dist_b2 > 1e-3:
        return None
    t_b1 = ((b1[0] - a1[0]) * dx + (b1[1] - a1[1]) * dy) / len_sq
    t_b2 = ((b2[0] - a1[0]) * dx + (b2[1] - a1[1]) * dy) / len_sq
    lo = max(0.0, min(t_b1, t_b2))
    hi = min(1.0, max(t_b1, t_b2))
    if (hi - lo) * seg_len <= 1e-2:
        return None
    s1 = (a1[0] + lo * dx, a1[1] + lo * dy)
    s2 = (a1[0] + hi * dx, a1[1] + hi * dy)
    return (s1, s2)


def _has_crossed_edge_interior_overlap(
    *,
    verts_a: Sequence[tuple[float, float]],
    verts_b: Sequence[tuple[float, float]],
) -> bool:
    """Return True if any sub-segment midpoint of polygon A lies strictly inside polygon B."""
    na, nb = len(verts_a), len(verts_b)
    for i in range(na):
        a1, a2 = verts_a[i], verts_a[(i + 1) % na]
        ts = [0.0, 1.0]
        for j in range(nb):
            params = _segment_intersection_param(p1=a1, p2=a2, q1=verts_b[j], q2=verts_b[(j + 1) % nb])
            if params is not None:
                ts.append(params[0])
        ts.sort()
        for k in range(len(ts) - 1):
            if ts[k + 1] - ts[k] <= 1e-4:
                continue
            tm = 0.5 * (ts[k] + ts[k + 1])
            mid = (a1[0] + tm * (a2[0] - a1[0]), a1[1] + tm * (a2[1] - a1[1]))
            if _point_strictly_inside_verts(pt=mid, verts=verts_b):
                return True
    return False


def _build_overlap_polygon(
    *,
    interior_pts: Sequence[tuple[float, float]],
    intersections: Sequence[tuple[float, float]],
) -> tuple[Point, ...]:
    """Order deduplicated interior and intersection points radially around their centroid."""
    raw_pts: list[tuple[float, float]] = []
    for pt in (*interior_pts, *intersections):
        if not any(math.hypot(pt[0] - e[0], pt[1] - e[1]) < 1e-2 for e in raw_pts):
            raw_pts.append(pt)
    if len(raw_pts) < 3:
        return ()
    cx = sum(p[0] for p in raw_pts) / len(raw_pts)
    cy = sum(p[1] for p in raw_pts) / len(raw_pts)
    raw_pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    return tuple(Point(x=p[0], y=p[1]) for p in raw_pts)


def _compute_polygon_pair_connection(
    *,
    index_a: int,
    verts_a: Sequence[tuple[float, float]],
    index_b: int,
    verts_b: Sequence[tuple[float, float]],
) -> WalkboxConnection | None:
    """Determine if two polygons overlap in interior area or share a positive-length boundary edge."""
    na, nb = len(verts_a), len(verts_b)
    if na < 3 or nb < 3:
        return None

    shared_edges: list[tuple[Point, Point]] = []
    intersections: list[tuple[float, float]] = []

    for i in range(na):
        a1, a2 = verts_a[i], verts_a[(i + 1) % na]
        for j in range(nb):
            b1, b2 = verts_b[j], verts_b[(j + 1) % nb]
            overlap_seg = _collinear_overlap_segment(a1=a1, a2=a2, b1=b1, b2=b2)
            if overlap_seg is not None:
                shared_edges.append(
                    (Point(x=overlap_seg[0][0], y=overlap_seg[0][1]), Point(x=overlap_seg[1][0], y=overlap_seg[1][1]))
                )
                continue
            params = _segment_intersection_param(p1=a1, p2=a2, q1=b1, q2=b2)
            if params is not None:
                t, _ = params
                intersections.append((a1[0] + t * (a2[0] - a1[0]), a1[1] + t * (a2[1] - a1[1])))

    interior_pts = [v for v in verts_a if _point_strictly_inside_verts(pt=v, verts=verts_b)] + [
        v for v in verts_b if _point_strictly_inside_verts(pt=v, verts=verts_a)
    ]
    has_interior_overlap = bool(interior_pts) or _has_crossed_edge_interior_overlap(verts_a=verts_a, verts_b=verts_b)

    if not shared_edges and not has_interior_overlap:
        return None

    overlap_poly = (
        _build_overlap_polygon(interior_pts=interior_pts, intersections=intersections) if has_interior_overlap else ()
    )
    unique_ix: list[Point] = []
    for ix, iy in intersections:
        if not any(math.hypot(ix - p.x, iy - p.y) < 1e-2 for p in unique_ix):
            unique_ix.append(Point(x=ix, y=iy))

    return WalkboxConnection(
        index_a=index_a,
        index_b=index_b,
        shared_edges=tuple(shared_edges),
        overlap_polygon=overlap_poly,
        intersection_points=tuple(unique_ix),
    )


def find_walkbox_connections(*, walkboxes: Sequence[Polygon]) -> list[WalkboxConnection]:
    """Identify all geometrically connected walkbox pairs (interior overlap or positive-length shared edge).

    Args:
        walkboxes: Sequence of walkbox polygons.

    Returns:
        List of WalkboxConnection descriptors for all connected pairs.
    """
    verts_list = [_extract_verts(polygon=wb) for wb in walkboxes]
    connections: list[WalkboxConnection] = []
    count = len(verts_list)
    for i in range(count):
        for j in range(i + 1, count):
            conn = _compute_polygon_pair_connection(
                index_a=i,
                verts_a=verts_list[i],
                index_b=j,
                verts_b=verts_list[j],
            )
            if conn is not None:
                connections.append(conn)
    return connections


def _min_dist_sq_to_polygon(*, pt: tuple[float, float], verts: Sequence[tuple[float, float]]) -> float:
    """Return squared Euclidean distance from pt to the nearest boundary edge of verts."""
    n = len(verts)
    min_d2 = float("inf")
    for i in range(n):
        cx, cy = closest_point_on_segment(pt=pt, seg_start=verts[i], seg_end=verts[(i + 1) % n])
        d2 = (pt[0] - cx) ** 2 + (pt[1] - cy) ** 2
        if d2 < min_d2:
            min_d2 = d2
    return min_d2


def find_connected_component_indices(*, start: Point, walkboxes: Sequence[Polygon]) -> list[int]:
    """Return sorted indices of active walkboxes reachable from start via overlap/shared-edge connectivity.

    If start lies outside all active walkboxes, snaps to the nearest active walkbox to establish
    the reachable connected component.

    Args:
        start: Reference starting coordinate.
        walkboxes: Sequence of active walkbox polygons.

    Returns:
        Sorted list of walkbox indices forming the reachable connected component.
    """
    if not walkboxes:
        return []

    verts_list = [_extract_verts(polygon=wb) for wb in walkboxes]
    pt = (float(start.x), float(start.y))

    seeds = [i for i, v in enumerate(verts_list) if _point_in_or_on_verts(pt=pt, verts=v)]
    if not seeds:
        best_idx = min(range(len(verts_list)), key=lambda i: _min_dist_sq_to_polygon(pt=pt, verts=verts_list[i]))
        seeds = [best_idx]

    adj: list[list[int]] = [[] for _ in range(len(walkboxes))]
    for conn in find_walkbox_connections(walkboxes=walkboxes):
        adj[conn.index_a].append(conn.index_b)
        adj[conn.index_b].append(conn.index_a)

    visited: set[int] = set(seeds)
    queue: deque[int] = deque()
    queue.extend(seeds)
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return sorted(visited)


def clamp_point_to_walkboxes(
    *,
    point: Point,
    walkboxes: Sequence[Polygon],
    reference_start: Point | None = None,
) -> Point:
    """Clamp a target point into the reachable connected component of active walkboxes.

    Args:
        point: Target coordinate to clamp.
        walkboxes: Sequence of active walkbox polygons.
        reference_start: Optional start coordinate restricting clamping to the reachable component.

    Returns:
        Clamped Point inside or on the boundary of the reachable walkbox component.
    """
    valid_walkboxes = [wb for wb in walkboxes if len(wb.vertices) >= 3]
    if not valid_walkboxes:
        return point

    if reference_start is not None:
        comp_indices = find_connected_component_indices(start=reference_start, walkboxes=valid_walkboxes)
        candidates = [valid_walkboxes[i] for i in comp_indices]
    else:
        candidates = valid_walkboxes

    verts_list = [_extract_verts(polygon=wb) for wb in candidates]
    pt = (float(point.x), float(point.y))

    for verts in verts_list:
        if _point_in_or_on_verts(pt=pt, verts=verts):
            return point

    closest_pt = pt
    min_dist_sq = float("inf")
    for verts in verts_list:
        n = len(verts)
        for i in range(n):
            cx, cy = closest_point_on_segment(pt=pt, seg_start=verts[i], seg_end=verts[(i + 1) % n])
            dist_sq = (pt[0] - cx) ** 2 + (pt[1] - cy) ** 2
            if dist_sq < min_dist_sq:
                min_dist_sq = dist_sq
                closest_pt = (cx, cy)

    return Point(x=round(closest_pt[0]), y=round(closest_pt[1]))


def _collect_polygon_split_params(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    verts: Sequence[tuple[float, float]],
    dx: float,
    dy: float,
    len_sq: float,
) -> list[float]:
    """Collect parameter values t in [0, 1] where p1-p2 meets edges or vertices of verts."""
    params_out: list[float] = []
    n = len(verts)
    for i in range(n):
        q1, q2 = verts[i], verts[(i + 1) % n]
        params = _segment_intersection_param(p1=p1, p2=p2, q1=q1, q2=q2)
        if params is not None:
            params_out.append(params[0])
            continue
        for q in (q1, q2):
            if _point_on_segment(pt=q, a=p1, b=p2):
                t = ((q[0] - p1[0]) * dx + (q[1] - p1[1]) * dy) / len_sq
                if 0.0 <= t <= 1.0:
                    params_out.append(t)
    return params_out


def is_segment_in_walkbox_union(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox_verts_list: Sequence[Sequence[tuple[float, float]]],
) -> bool:
    """Return True if the entire closed segment p1-p2 lies inside the union of walkbox polygons.

    Args:
        p1: Segment start coordinate.
        p2: Segment end coordinate.
        walkbox_verts_list: Pre-extracted polygon vertex sequences.

    Returns:
        True if every point along p1-p2 lies within at least one polygon in the union.
    """
    if not walkbox_verts_list:
        return True

    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    len_sq = dx * dx + dy * dy
    if len_sq <= 1e-9:
        return any(_point_in_or_on_verts(pt=p1, verts=v) for v in walkbox_verts_list)

    ts: list[float] = [0.0, 1.0]
    for verts in walkbox_verts_list:
        ts.extend(_collect_polygon_split_params(p1=p1, p2=p2, verts=verts, dx=dx, dy=dy, len_sq=len_sq))

    ts.sort()
    for i in range(len(ts) - 1):
        if ts[i + 1] - ts[i] <= 1e-6:
            continue
        tm = 0.5 * (ts[i] + ts[i + 1])
        mid = (p1[0] + tm * dx, p1[1] + tm * dy)
        if not any(_point_in_or_on_verts(pt=mid, verts=v) for v in walkbox_verts_list):
            return False
    return True


def is_composite_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox_verts_list: Sequence[Sequence[tuple[float, float]]],
    obstacles: Sequence[Polygon],
) -> bool:
    """Verify straight line p1-p2 stays within walkbox union and avoids all obstacles."""
    if not is_segment_in_walkbox_union(p1=p1, p2=p2, walkbox_verts_list=walkbox_verts_list):
        return False
    return is_obstacles_los_clear(p1=p1, p2=p2, obstacles=obstacles)


def collect_composite_walkbox_nodes(
    *,
    walkboxes: Sequence[Polygon],
    margin: float,
) -> list[tuple[float, float]]:
    """Collect candidate visibility-graph waypoints across a connected set of walkboxes.

    Includes individual walkbox reflex corner nodes, shared-edge portal midpoints/endpoints,
    and inward-nudged boundary intersection corners.

    Args:
        walkboxes: Connected walkbox polygons.
        margin: Clearance margin in virtual pixels.

    Returns:
        Deduplicated list of (x, y) candidate navigation nodes inside the walkbox union.
    """
    verts_list = [_extract_verts(polygon=wb) for wb in walkboxes]
    nodes: list[tuple[float, float]] = []

    def _try_add(*, pt: tuple[float, float]) -> None:
        if any(_point_in_or_on_verts(pt=pt, verts=v) for v in verts_list):
            add_unique_nav_node(unique_nodes=nodes, pt=pt)

    for wb in walkboxes:
        for pt in get_walkbox_nav_nodes(walkbox=wb, margin=margin):
            _try_add(pt=pt)

    connections = find_walkbox_connections(walkboxes=walkboxes)
    diag = margin * 0.7071
    offsets = (
        (margin, 0.0),
        (-margin, 0.0),
        (0.0, margin),
        (0.0, -margin),
        (diag, diag),
        (diag, -diag),
        (-diag, diag),
        (-diag, -diag),
    )

    for conn in connections:
        for s1, s2 in conn.shared_edges:
            mid = (0.5 * (s1.x + s2.x), 0.5 * (s1.y + s2.y))
            _try_add(pt=mid)
            edge_len = math.hypot(s2.x - s1.x, s2.y - s1.y)
            if edge_len > 1e-3:
                inset = min(margin, edge_len * 0.25)
                ux, uy = (s2.x - s1.x) / edge_len, (s2.y - s1.y) / edge_len
                _try_add(pt=(s1.x + ux * inset, s1.y + uy * inset))
                _try_add(pt=(s2.x - ux * inset, s2.y - uy * inset))
        for ix in conn.intersection_points:
            _try_add(pt=(ix.x, ix.y))
            for ox, oy in offsets:
                _try_add(pt=(ix.x + ox, ix.y + oy))

    return nodes


@lru_cache(maxsize=64)
def _build_composite_graph_cached(
    *,
    walkbox_verts_list: tuple[tuple[tuple[float, float], ...], ...],
    obstacle_verts_list: tuple[tuple[tuple[float, float], ...], ...],
    character_radius: float,
) -> CompositeVisibilityGraph:
    """Build and cache static composite visibility graph for immutable walkbox/obstacle tuples."""
    margin = max(2.0, character_radius * 0.25)
    walkboxes = [Polygon(vertices=[Point(x=x, y=y) for x, y in v]) for v in walkbox_verts_list]
    obstacles = [Polygon(vertices=[Point(x=x, y=y) for x, y in v]) for v in obstacle_verts_list]

    nodes = collect_composite_walkbox_nodes(walkboxes=walkboxes, margin=margin)
    for obs_node in get_obstacle_nav_nodes(obstacles=obstacles, walkbox=None, margin=margin):
        if any(_point_in_or_on_verts(pt=obs_node, verts=v) for v in walkbox_verts_list):
            add_unique_nav_node(unique_nodes=nodes, pt=obs_node)

    n = len(nodes)
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if is_composite_los_clear(
                p1=nodes[i],
                p2=nodes[j],
                walkbox_verts_list=walkbox_verts_list,
                obstacles=obstacles,
            ):
                dist = math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1])
                adj[i].append((j, dist))
                adj[j].append((i, dist))

    return CompositeVisibilityGraph(
        nodes=tuple(nodes),
        adj=tuple(tuple(row) for row in adj),
        walkbox_verts_list=walkbox_verts_list,
        obstacle_verts_list=obstacle_verts_list,
    )


def clear_composite_visibility_graph_cache() -> None:
    """Evict all LRU-cached multi-walkbox visibility graphs to reclaim memory between scenes or tests."""
    _build_composite_graph_cached.cache_clear()


def get_or_build_composite_visibility_graph(
    *,
    walkboxes: Sequence[Polygon],
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> CompositeVisibilityGraph:
    """Retrieve or build the cached composite visibility graph for connected walkboxes."""
    wb_verts = tuple(_extract_verts(polygon=wb) for wb in walkboxes)
    obs_verts = tuple(_extract_verts(polygon=obs) for obs in obstacles if obs.vertices and len(obs.vertices) >= 3)
    return _build_composite_graph_cached(
        walkbox_verts_list=wb_verts,
        obstacle_verts_list=obs_verts,
        character_radius=float(character_radius),
    )


def connect_composite_endpoints(
    *,
    static_graph: CompositeVisibilityGraph,
    start: tuple[float, float],
    end: tuple[float, float],
    obstacles: Sequence[Polygon],
) -> tuple[list[tuple[float, float]], list[list[tuple[int, float]]], int, int]:
    """Attach dynamic start and end coordinates to a cached composite visibility graph."""
    nodes = list(static_graph.nodes)
    adj: list[list[tuple[int, float]]] = [list(row) for row in static_graph.adj]

    def _attach(*, pt: tuple[float, float]) -> int:
        prev_len = len(nodes)
        idx = add_unique_nav_node(unique_nodes=nodes, pt=pt)
        if len(nodes) == prev_len:
            return idx
        adj.append([])
        for other_idx in range(prev_len):
            other_pt = nodes[other_idx]
            if is_composite_los_clear(
                p1=pt,
                p2=other_pt,
                walkbox_verts_list=static_graph.walkbox_verts_list,
                obstacles=obstacles,
            ):
                dist = math.hypot(pt[0] - other_pt[0], pt[1] - other_pt[1])
                adj[idx].append((other_idx, dist))
                adj[other_idx].append((idx, dist))
        return idx

    start_idx = _attach(pt=start)
    end_idx = _attach(pt=end)
    return nodes, adj, start_idx, end_idx


def smooth_composite_path(
    *,
    raw_path: Sequence[tuple[float, float]],
    walkbox_verts_list: Sequence[Sequence[tuple[float, float]]],
    obstacles: Sequence[Polygon],
) -> list[Point]:
    """Apply line-of-sight string pulling across a multi-walkbox union."""
    smooth: list[tuple[float, float]] = [raw_path[0]]
    curr_p = 0
    while curr_p < len(raw_path) - 1:
        next_p = len(raw_path) - 1
        while next_p > curr_p + 1:
            if is_composite_los_clear(
                p1=raw_path[curr_p],
                p2=raw_path[next_p],
                walkbox_verts_list=walkbox_verts_list,
                obstacles=obstacles,
            ):
                break
            next_p -= 1
        smooth.append(raw_path[next_p])
        curr_p = next_p
    return [Point(x=round(pt[0]), y=round(pt[1])) for pt in smooth]


__all__ = [
    "CompositeVisibilityGraph",
    "WalkboxConnection",
    "clamp_point_to_walkboxes",
    "clear_composite_visibility_graph_cache",
    "collect_composite_walkbox_nodes",
    "connect_composite_endpoints",
    "find_connected_component_indices",
    "find_walkbox_connections",
    "get_or_build_composite_visibility_graph",
    "is_composite_los_clear",
    "is_segment_in_walkbox_union",
    "smooth_composite_path",
]
