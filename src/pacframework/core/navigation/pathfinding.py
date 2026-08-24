import heapq
import math
from collections.abc import Sequence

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

    return Point(x=round(closest_pt[0]), y=round(closest_pt[1]))


def clamp_point_outside_obstacles(point: Point, obstacles: Sequence[Polygon]) -> Point:
    """Clamp a point to the nearest exterior edge of any obstacle it might be inside.

    Args:
        point: Target coordinate.
        obstacles: Sequence of obstacle polygons.

    Returns:
        Point outside all obstacles.
    """
    cur_pt = point
    for obs in obstacles:
        if len(obs.vertices) >= 3 and obs.inside(cur_pt):
            px, py = float(cur_pt.x), float(cur_pt.y)
            closest_pt = (px, py)
            min_dist_sq = float("inf")
            n = len(obs.vertices)
            for i in range(n):
                ax, ay = float(obs.vertices[i].x), float(obs.vertices[i].y)
                bx, by = float(obs.vertices[(i + 1) % n].x), float(obs.vertices[(i + 1) % n].y)
                cx, cy = _closest_point_on_segment(px, py, ax, ay, bx, by)
                dist_sq = (px - cx) ** 2 + (py - cy) ** 2
                if dist_sq < min_dist_sq:
                    min_dist_sq = dist_sq
                    closest_pt = (cx, cy)
            cur_pt = Point(x=round(closest_pt[0]), y=round(closest_pt[1]))
    return cur_pt


def _segments_intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> bool:
    """Check if line segment p1-p2 strictly intersects line segment p3-p4."""

    def ccw(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (c[1] - a[1]) * (b[0] - a[0]) - (c[0] - a[0]) * (b[1] - a[1])

    d1 = ccw(p3, p4, p1)
    d2 = ccw(p3, p4, p2)
    d3 = ccw(p1, p2, p3)
    d4 = ccw(p1, p2, p4)

    # Check if straddling strictly
    return bool(
        ((d1 > 1e-6 and d2 < -1e-6) or (d1 < -1e-6 and d2 > 1e-6))
        and ((d3 > 1e-6 and d4 < -1e-6) or (d3 < -1e-6 and d4 > 1e-6))
    )


def _point_inside_polygon(px: float, py: float, vertices: list[tuple[float, float]]) -> bool:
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


def _is_line_of_sight_clear(
    p1: tuple[float, float],
    p2: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float = 0.0,
) -> bool:
    """Determine if a direct straight line between p1 and p2 is walkable."""
    walkbox_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices] if walkbox else []

    # If walkbox exists, check if segment crosses any walkbox boundary edge
    if walkbox and len(walkbox_verts) >= 3:
        n = len(walkbox_verts)
        for i in range(n):
            w1 = walkbox_verts[i]
            w2 = walkbox_verts[(i + 1) % n]
            if _segments_intersect(p1, p2, w1, w2):
                return False

        # Dense sampling along segment to verify it does not exit non-convex walkbox
        for step in range(1, 20):
            t = step / 20.0
            sx = p1[0] + t * (p2[0] - p1[0])
            sy = p1[1] + t * (p2[1] - p1[1])
            if not _point_inside_polygon(sx, sy, walkbox_verts):
                return False

    # Check intersection with any obstacle edges and inflated obstacle containment
    margin = max(0.0, character_radius)
    for obs in obstacles:
        if not obs.vertices or len(obs.vertices) < 3:
            continue
        obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
        min_x = min(v[0] for v in obs_verts) - margin
        max_x = max(v[0] for v in obs_verts) + margin
        min_y = min(v[1] for v in obs_verts) - margin
        max_y = max(v[1] for v in obs_verts) + margin

        inflated_box = [
            (min_x, min_y),
            (max_x, min_y),
            (max_x, max_y),
            (min_x, max_y),
        ]

        n_box = len(inflated_box)
        for i in range(n_box):
            o1 = inflated_box[i]
            o2 = inflated_box[(i + 1) % n_box]
            if _segments_intersect(p1, p2, o1, o2):
                return False

        for step in range(1, 20):
            t = step / 20.0
            sx = p1[0] + t * (p2[0] - p1[0])
            sy = p1[1] + t * (p2[1] - p1[1])
            if _point_inside_polygon(sx, sy, inflated_box):
                return False

    return True


def _generate_nav_nodes(
    start: tuple[float, float],
    end: tuple[float, float],
    walkbox: Polygon | None,
    obstacles: Sequence[Polygon],
    margin: float = 12.0,
) -> list[tuple[float, float]]:
    """Generate candidate waypoint nodes including start, end, and offset obstacle / walkbox corners."""
    nodes: list[tuple[float, float]] = [start, end]

    # Walkbox vertices and offset inner corners
    if walkbox and len(walkbox.vertices) >= 3:
        wb_verts = [(float(v.x), float(v.y)) for v in walkbox.vertices]
        n = len(wb_verts)
        for i in range(n):
            curr = wb_verts[i]
            # Add corner itself if inside
            nodes.append(curr)
            # Add inward offsets
            for dx in (-margin, 0.0, margin):
                for dy in (-margin, 0.0, margin):
                    if dx == 0 and dy == 0:
                        continue
                    cand = (curr[0] + dx, curr[1] + dy)
                    if _point_inside_polygon(cand[0], cand[1], wb_verts):
                        nodes.append(cand)

    # Obstacle outer corners with clearance margin
    for obs in obstacles:
        if not obs.vertices or len(obs.vertices) < 3:
            continue
        obs_verts = [(float(v.x), float(v.y)) for v in obs.vertices]
        min_x = min(v[0] for v in obs_verts) - margin
        max_x = max(v[0] for v in obs_verts) + margin
        min_y = min(v[1] for v in obs_verts) - margin
        max_y = max(v[1] for v in obs_verts) + margin

        # Add rectangular clearance corners
        for cx, cy in [
            (min_x, min_y),
            (max_x, min_y),
            (max_x, max_y),
            (min_x, max_y),
        ]:
            if not walkbox or _point_inside_polygon(cx, cy, [(float(v.x), float(v.y)) for v in walkbox.vertices]):
                nodes.append((cx, cy))

    # Remove duplicates
    unique_nodes: list[tuple[float, float]] = []
    for node in nodes:
        if not any(math.hypot(node[0] - u[0], node[1] - u[1]) < 0.5 for u in unique_nodes):
            unique_nodes.append(node)

    return unique_nodes


def find_path(
    start: Point,
    end: Point,
    walkbox: Polygon | None = None,
    obstacles: Sequence[Polygon] | None = None,
    character_radius: float = 12.0,
) -> list[Point]:
    """Find a walkable path from start to end within the walkbox polygon, navigating around obstacles.

    Args:
        start: Starting position.
        end: Target position.
        walkbox: Optional walkable area polygon.
        obstacles: Optional sequence of obstacle polygons to avoid.
        character_radius: Clearance radius of the character for obstacle avoidance.

    Returns:
        List of waypoints from start to target.
    """
    obs_list = list(obstacles) if obstacles else []

    # 1. Clamp target to walkbox boundary if out of bounds
    target = end
    if walkbox and len(walkbox.vertices) >= 3:
        target = clamp_point_to_walkbox(target, walkbox)

    # 2. Clamp target outside obstacles if inside
    if obs_list:
        target = clamp_point_outside_obstacles(target, obs_list)
        if walkbox and len(walkbox.vertices) >= 3:
            target = clamp_point_to_walkbox(target, walkbox)

    p_start = (float(start.x), float(start.y))
    p_end = (float(target.x), float(target.y))

    # Fast path: Check direct Line of Sight
    if _is_line_of_sight_clear(p_start, p_end, walkbox, obs_list, character_radius=character_radius):
        return [start, target]

    # Build Visibility Graph nodes
    nodes = _generate_nav_nodes(p_start, p_end, walkbox, obs_list, margin=character_radius)

    # A* Search over visibility graph
    start_idx = 0
    end_idx = 1

    # Adjacency
    n_count = len(nodes)
    adj: list[list[tuple[int, float]]] = [[] for _ in range(n_count)]
    for i in range(n_count):
        for j in range(i + 1, n_count):
            if _is_line_of_sight_clear(nodes[i], nodes[j], walkbox, obs_list, character_radius=character_radius):
                dist = math.hypot(nodes[i][0] - nodes[j][0], nodes[i][1] - nodes[j][1])
                adj[i].append((j, dist))
                adj[j].append((i, dist))

    def heuristic(idx: int) -> float:
        return math.hypot(nodes[idx][0] - nodes[end_idx][0], nodes[idx][1] - nodes[end_idx][1])

    open_set: list[tuple[float, float, int]] = [(heuristic(start_idx), 0.0, start_idx)]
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
                heapq.heappush(open_set, (tentative_g + heuristic(neighbor), tentative_g, neighbor))

    if not found:
        # Fallback if no full path found
        return [start, target]

    # Reconstruct path
    curr_idx = end_idx
    path_indices = [curr_idx]
    while curr_idx in came_from:
        curr_idx = came_from[curr_idx]
        path_indices.append(curr_idx)
    path_indices.reverse()

    raw_path = [nodes[i] for i in path_indices]

    # String Pulling (Line of Sight Post-Processing / Pruning)
    smooth_path: list[tuple[float, float]] = [raw_path[0]]
    curr_p = 0
    while curr_p < len(raw_path) - 1:
        # Look ahead as far as possible
        next_p = len(raw_path) - 1
        while next_p > curr_p + 1:
            if _is_line_of_sight_clear(
                raw_path[curr_p], raw_path[next_p], walkbox, obs_list, character_radius=character_radius
            ):
                break
            next_p -= 1
        smooth_path.append(raw_path[next_p])
        curr_p = next_p

    return [Point(x=round(pt[0]), y=round(pt[1])) for pt in smooth_path]
