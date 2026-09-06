import heapq
import math
from collections.abc import Sequence

from pacframework.core.navigation.geometry import Point, Polygon


def _closest_point_on_segment(
    *,
    pt: tuple[float, float],
    seg_start: tuple[float, float],
    seg_end: tuple[float, float],
) -> tuple[float, float]:
    """Find closest point on segment AB to point P."""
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


def clamp_point_to_walkbox(*, point: Point, walkbox: Polygon) -> Point:
    """Clamp a target point to the nearest boundary edge of a walkbox polygon if out of bounds.

    Args:
        point: Target coordinate.
        walkbox: Polygon vertices.

    Returns:
        Clamped Point within or on the boundary of the walkbox.
    """
    if walkbox.inside(target_point=point):
        return point

    px, py = float(point.x), float(point.y)
    closest_pt = (px, py)
    min_dist_sq = float("inf")
    n = len(walkbox.vertices)

    for i in range(n):
        ax, ay = float(walkbox.vertices[i].x), float(walkbox.vertices[i].y)
        bx, by = float(walkbox.vertices[(i + 1) % n].x), float(walkbox.vertices[(i + 1) % n].y)
        cx, cy = _closest_point_on_segment(pt=(px, py), seg_start=(ax, ay), seg_end=(bx, by))
        dist_sq = (px - cx) ** 2 + (py - cy) ** 2
        if dist_sq < min_dist_sq:
            min_dist_sq = dist_sq
            closest_pt = (cx, cy)

    return Point(x=round(closest_pt[0]), y=round(closest_pt[1]))


def clamp_point_outside_obstacles(*, point: Point, obstacles: Sequence[Polygon]) -> Point:
    """Clamp a point to the nearest exterior edge of any obstacle it might be inside.

    Args:
        point: Target coordinate.
        obstacles: Sequence of obstacle polygons.

    Returns:
        Point outside all obstacles.
    """
    cur_pt = point
    for obs in obstacles:
        if len(obs.vertices) >= 3 and obs.inside(target_point=cur_pt):
            px, py = float(cur_pt.x), float(cur_pt.y)
            closest_pt = (px, py)
            min_dist_sq = float("inf")
            n = len(obs.vertices)
            for i in range(n):
                ax, ay = float(obs.vertices[i].x), float(obs.vertices[i].y)
                bx, by = float(obs.vertices[(i + 1) % n].x), float(obs.vertices[(i + 1) % n].y)
                cx, cy = _closest_point_on_segment(pt=(px, py), seg_start=(ax, ay), seg_end=(bx, by))
                dist_sq = (px - cx) ** 2 + (py - cy) ** 2
                if dist_sq < min_dist_sq:
                    min_dist_sq = dist_sq
                    closest_pt = (cx, cy)
            cur_pt = Point(x=round(closest_pt[0]), y=round(closest_pt[1]))
    return cur_pt


def _segments_intersect(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> bool:
    """Check if line segment p1-p2 strictly intersects line segment p3-p4."""

    def ccw(*, a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (c[1] - a[1]) * (b[0] - a[0]) - (c[0] - a[0]) * (b[1] - a[1])

    d1 = ccw(a=p3, b=p4, c=p1)
    d2 = ccw(a=p3, b=p4, c=p2)
    d3 = ccw(a=p1, b=p2, c=p3)
    d4 = ccw(a=p1, b=p2, c=p4)

    # Check if straddling strictly
    return bool(
        ((d1 > 1e-6 and d2 < -1e-6) or (d1 < -1e-6 and d2 > 1e-6))
        and ((d3 > 1e-6 and d4 < -1e-6) or (d3 < -1e-6 and d4 > 1e-6))
    )


def _point_inside_polygon(*, px: float, py: float, vertices: list[tuple[float, float]]) -> bool:
    """Ray-casting point-in-polygon check for float coordinates."""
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


def _is_walkbox_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox_verts: list[tuple[float, float]],
) -> bool:
    """Verify segment does not cross walkbox boundaries or exit non-convex walkbox."""
    if len(walkbox_verts) < 3:
        return True
    n = len(walkbox_verts)
    for i in range(n):
        w1 = walkbox_verts[i]
        w2 = walkbox_verts[(i + 1) % n]
        if _segments_intersect(p1=p1, p2=p2, p3=w1, p4=w2):
            return False

    for step in range(1, 20):
        t = step / 20.0
        sx = p1[0] + t * (p2[0] - p1[0])
        sy = p1[1] + t * (p2[1] - p1[1])
        if not _point_inside_polygon(px=sx, py=sy, vertices=walkbox_verts):
            return False
    return True


def _is_obstacles_los_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    obstacles: Sequence[Polygon],
) -> bool:
    """Verify segment does not collide with or penetrate obstacle polygons."""
    for obs in obstacles:
        if not obs.vertices or len(obs.vertices) < 3:
            continue
        obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
        n_obs = len(obs_verts)

        for i in range(n_obs):
            o1 = obs_verts[i]
            o2 = obs_verts[(i + 1) % n_obs]
            if _segments_intersect(p1=p1, p2=p2, p3=o1, p4=o2):
                return False

        for step in range(1, 20):
            t = step / 20.0
            sx = p1[0] + t * (p2[0] - p1[0])
            sy = p1[1] + t * (p2[1] - p1[1])
            if _point_inside_polygon(px=sx, py=sy, vertices=obs_verts):
                return False
    return True


def _is_line_of_sight_clear(
    *,
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float = 0.0,
) -> bool:
    """Determine if a direct straight line between p1 and p2 is walkable."""
    walkbox_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox else []

    # If points are identical, check if point is inside walkbox and outside obstacles
    if math.hypot(p1[0] - p2[0], p1[1] - p2[1]) < 0.5:
        if walkbox_verts and not _point_inside_polygon(px=p1[0], py=p1[1], vertices=walkbox_verts):
            return False
        for obs in obstacles:
            if obs.vertices and len(obs.vertices) >= 3:
                obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
                if _point_inside_polygon(px=p1[0], py=p1[1], vertices=obs_verts):
                    return False
        return True

    if not _is_walkbox_los_clear(p1=p1, p2=p2, walkbox_verts=walkbox_verts):
        return False

    return _is_obstacles_los_clear(p1=p1, p2=p2, obstacles=obstacles)


def _get_walkbox_nav_nodes(*, walkbox: Polygon, margin: float) -> list[tuple[float, float]]:
    """Generate corner candidate nodes from walkbox polygon with inward offsets."""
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
            if _point_inside_polygon(px=cand[0], py=cand[1], vertices=wb_verts):
                nodes.append(cand)
    return nodes


def _get_obstacle_nav_nodes(
    *,
    obstacles: Sequence[Polygon],
    walkbox: Polygon | None,
    margin: float,
) -> list[tuple[float, float]]:
    """Generate bounding corner clearance candidate nodes from obstacles."""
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
            if not wb_verts or _point_inside_polygon(px=cx, py=cy, vertices=wb_verts):
                nodes.append((cx, cy))
    return nodes


def _add_unique_nav_node(*, unique_nodes: list[tuple[float, float]], pt: tuple[float, float]) -> int:
    """Add a point to unique_nodes list if not already present, returning its index."""
    for idx, u in enumerate(unique_nodes):
        if math.hypot(pt[0] - u[0], pt[1] - u[1]) < 0.5:
            return idx
    unique_nodes.append(pt)
    return len(unique_nodes) - 1


def _generate_nav_nodes(
    *,
    start: tuple[float, float],
    end: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    margin: float = 12.0,
) -> tuple[list[tuple[float, float]], int, int]:
    """Generate candidate waypoint nodes and return (nodes, start_idx, end_idx)."""
    unique_nodes: list[tuple[float, float]] = []

    start_idx = _add_unique_nav_node(unique_nodes=unique_nodes, pt=start)
    end_idx = _add_unique_nav_node(unique_nodes=unique_nodes, pt=end)

    if walkbox and len(walkbox.vertices) >= 3:
        for n in _get_walkbox_nav_nodes(walkbox=walkbox, margin=margin):
            _add_unique_nav_node(unique_nodes=unique_nodes, pt=n)

    for n in _get_obstacle_nav_nodes(obstacles=obstacles, walkbox=walkbox, margin=margin):
        _add_unique_nav_node(unique_nodes=unique_nodes, pt=n)

    return unique_nodes, start_idx, end_idx


def _smooth_path(
    *,
    raw_path: list[tuple[float, float]],
    walkbox: Polygon | None,
    obstacles: list[Polygon],
    character_radius: float,
) -> list[Point]:
    """Apply line-of-sight ray-cast string pulling to simplify piecewise path waypoints."""
    smooth: list[tuple[float, float]] = [raw_path[0]]
    curr_p = 0
    while curr_p < len(raw_path) - 1:
        next_p = len(raw_path) - 1
        while next_p > curr_p + 1:
            if _is_line_of_sight_clear(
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


def _build_visibility_graph(
    *,
    nodes: list[tuple[float, float]],
    walkbox: Polygon | None,
    obstacles: list[Polygon],
    character_radius: float,
) -> list[list[tuple[int, float]]]:
    """Construct adjacency list for visibility graph."""
    n_count = len(nodes)
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n_count)]
    for i in range(n_count):
        for j in range(i + 1, n_count):
            if _is_line_of_sight_clear(
                p1=nodes[i], p2=nodes[j], walkbox=walkbox, obstacles=obstacles, character_radius=character_radius
            ):
                dist = math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1])
                adj[i].append((j, dist))
                adj[j].append((i, dist))
    return adj


def _reconstruct_path(
    *, came_from: dict[int, int], end_idx: int, nodes: list[tuple[float, float]]
) -> list[tuple[float, float]]:
    """Reconstruct path from came_from mapping."""
    curr_idx = end_idx
    path_indices = [curr_idx]
    while curr_idx in came_from:
        curr_idx = came_from[curr_idx]
        path_indices.append(curr_idx)
    path_indices.reverse()
    return [nodes[i] for i in path_indices]


def _astar_search(
    *,
    nodes: list[tuple[float, float]],
    start_idx: int = 0,
    end_idx: int = 1,
    walkbox: Polygon | None,
    obstacles: list[Polygon],
    character_radius: float,
) -> list[tuple[float, float]] | None:
    """Run A* search over visibility graph constructed from candidate nodes."""
    if start_idx == end_idx:
        return [nodes[start_idx]]

    adj = _build_visibility_graph(nodes=nodes, walkbox=walkbox, obstacles=obstacles, character_radius=character_radius)

    def heuristic(*, idx: int) -> float:
        return math.hypot(nodes[idx][0] - nodes[end_idx][0], nodes[idx][1] - nodes[end_idx][1])

    open_set: list[tuple[float, float, int]] = [(heuristic(idx=start_idx), 0.0, start_idx)]
    g_score: dict[int, float] = {start_idx: 0.0}
    came_from: dict[int, int] = {}
    found = False

    while open_set:
        _, current_g, current = heapq.heappop(open_set)
        if current == end_idx:
            found = True
            break
        if current_g > g_score.get(current, float("inf")):
            continue
        for neighbor, edge_cost in adj[current]:
            tentative_g = current_g + edge_cost
            if tentative_g < g_score.get(neighbor, float("inf")):
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                heapq.heappush(open_set, (tentative_g + heuristic(idx=neighbor), tentative_g, neighbor))

    return _reconstruct_path(came_from=came_from, end_idx=end_idx, nodes=nodes) if found else None


def find_path(
    *,
    start: Point,
    end: Point,
    walkbox: Polygon | None = None,
    obstacles: Sequence[Polygon] | None = None,
    character_radius: float = 12.0,
) -> list[Point]:
    """Find a walkable path from start to end within the walkbox polygon, navigating around obstacles.

    Args:
        start: Starting Point coordinate.
        end: Desired target Point coordinate.
        walkbox: Optional walkbox Polygon constraining movement.
        obstacles: Optional sequence of obstacle Polygons to navigate around.
        character_radius: Clearance radius around obstacle and walkbox boundaries.

    Returns:
        List of Point waypoints forming the smoothed path.
    """
    obs_list = list(obstacles) if obstacles else []

    target = end
    if walkbox and len(walkbox.vertices) >= 3:
        target = clamp_point_to_walkbox(point=target, walkbox=walkbox)

    if obs_list:
        target = clamp_point_outside_obstacles(point=target, obstacles=obs_list)
        if walkbox and len(walkbox.vertices) >= 3:
            target = clamp_point_to_walkbox(point=target, walkbox=walkbox)

    p_start = (float(start.x), float(start.y))
    p_end = (float(target.x), float(target.y))

    # Fast check: already at destination
    if math.hypot(p_start[0] - p_end[0], p_start[1] - p_end[1]) < 0.5:
        return [start]

    if _is_line_of_sight_clear(
        p1=p_start, p2=p_end, walkbox=walkbox, obstacles=obs_list, character_radius=character_radius
    ):
        return [start, target]

    nodes, start_idx, end_idx = _generate_nav_nodes(
        start=p_start, end=p_end, walkbox=walkbox, obstacles=obs_list, margin=character_radius
    )
    raw_path = _astar_search(
        nodes=nodes,
        start_idx=start_idx,
        end_idx=end_idx,
        walkbox=walkbox,
        obstacles=obs_list,
        character_radius=character_radius,
    )
    if not raw_path:
        return [start, target]

    return _smooth_path(raw_path=raw_path, walkbox=walkbox, obstacles=obs_list, character_radius=character_radius)
