"""Pathfinding orchestrator coordinating walkbox clamping, obstacle avoidance, and A* navigation."""

import math
from collections.abc import Sequence

from pacframework.core.navigation.astar import run_astar_search
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.visibility_graph import (
    closest_point_on_segment,
    connect_dynamic_endpoints,
    get_or_build_static_visibility_graph,
    is_line_of_sight_clear,
    smooth_path,
)
from pacframework.core.navigation.walkbox_graph import (
    clamp_point_to_walkboxes,
    connect_composite_endpoints,
    find_connected_component_indices,
    get_or_build_composite_visibility_graph,
    is_composite_los_clear,
    smooth_composite_path,
)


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
        cx, cy = closest_point_on_segment(pt=(px, py), seg_start=(ax, ay), seg_end=(bx, by))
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
                cx, cy = closest_point_on_segment(pt=(px, py), seg_start=(ax, ay), seg_end=(bx, by))
                dist_sq = (px - cx) ** 2 + (py - cy) ** 2
                if dist_sq < min_dist_sq:
                    min_dist_sq = dist_sq
                    closest_pt = (cx, cy)
            cur_pt = Point(x=round(closest_pt[0]), y=round(closest_pt[1]))
    return cur_pt


def _find_composite_path(
    *,
    start: Point,
    target: Point,
    p_end: tuple[float, float],
    reachable: Sequence[Polygon],
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> list[Point]:
    """Compute smoothed path across two or more connected walkboxes."""
    static_comp = get_or_build_composite_visibility_graph(
        walkboxes=reachable,
        obstacles=obstacles,
        character_radius=character_radius,
    )
    clamped_start = clamp_point_to_walkboxes(point=start, walkboxes=reachable, reference_start=start)
    p_comp_start = (float(clamped_start.x), float(clamped_start.y))
    if is_composite_los_clear(
        p1=p_comp_start,
        p2=p_end,
        walkbox_verts_list=static_comp.walkbox_verts_list,
        obstacles=obstacles,
    ):
        return [start, target]

    nodes, adj, start_idx, end_idx = connect_composite_endpoints(
        static_graph=static_comp,
        start=p_comp_start,
        end=p_end,
        obstacles=obstacles,
    )
    raw_path = run_astar_search(nodes=nodes, adj=adj, start_idx=start_idx, end_idx=end_idx)
    if not raw_path:
        return [start]

    smoothed = smooth_composite_path(
        raw_path=raw_path,
        walkbox_verts_list=static_comp.walkbox_verts_list,
        obstacles=obstacles,
    )
    if smoothed and (smoothed[0].x != start.x or smoothed[0].y != start.y):
        smoothed.insert(0, start)
    return smoothed


def _find_single_walkbox_path(
    *,
    start: Point,
    target: Point,
    p_end: tuple[float, float],
    single_wb: Polygon | None,
    obstacles: Sequence[Polygon],
    character_radius: float,
) -> list[Point]:
    """Compute smoothed path inside a single walkbox (or unconstrained space), clamping out-of-bounds start."""
    clamped_start = clamp_point_to_walkbox(point=start, walkbox=single_wb) if single_wb is not None else start
    p_walk_start = (float(clamped_start.x), float(clamped_start.y))
    start_was_outside = clamped_start.x != start.x or clamped_start.y != start.y

    if math.hypot(p_walk_start[0] - p_end[0], p_walk_start[1] - p_end[1]) < 0.5:
        return [start, target]

    if is_line_of_sight_clear(
        p1=p_walk_start, p2=p_end, walkbox=single_wb, obstacles=obstacles, character_radius=character_radius
    ):
        return [start, clamped_start, target] if start_was_outside else [start, target]

    static_graph = get_or_build_static_visibility_graph(
        walkbox=single_wb,
        obstacles=obstacles,
        character_radius=character_radius,
    )
    nodes, adj, start_idx, end_idx = connect_dynamic_endpoints(
        static_graph=static_graph,
        start=p_walk_start,
        end=p_end,
    )
    raw_path = run_astar_search(nodes=nodes, adj=adj, start_idx=start_idx, end_idx=end_idx)
    if not raw_path:
        return [start]

    smoothed = smooth_path(raw_path=raw_path, walkbox=single_wb, obstacles=obstacles, character_radius=character_radius)
    if smoothed and (smoothed[0].x != start.x or smoothed[0].y != start.y):
        smoothed.insert(0, start)
    return smoothed


def find_path(
    *,
    start: Point,
    end: Point,
    walkboxes: Sequence[Polygon] | None = None,
    obstacles: Sequence[Polygon] | None = None,
    character_radius: float = 12.0,
) -> list[Point]:
    """Find a walkable path from start to end within active walkbox polygons, navigating around obstacles.

    Args:
        start: Starting Point coordinate.
        end: Desired target Point coordinate.
        walkboxes: Optional sequence of active walkbox Polygons constraining movement.
            An empty sequence blocks movement and returns [start].
        obstacles: Optional sequence of obstacle Polygons to navigate around.
        character_radius: Clearance radius around obstacle and walkbox boundaries.

    Returns:
        List of Point waypoints forming the smoothed path.
    """
    obs_list = list(obstacles) if obstacles else []
    reachable: list[Polygon] = []
    if walkboxes is not None:
        valid_walkboxes = [wb for wb in walkboxes if len(wb.vertices) >= 3]
        if not valid_walkboxes:
            return [start]
        comp_indices = find_connected_component_indices(start=start, walkboxes=valid_walkboxes)
        reachable = [valid_walkboxes[i] for i in comp_indices]

    target = clamp_point_to_walkboxes(point=end, walkboxes=reachable, reference_start=start) if reachable else end
    if obs_list:
        target = clamp_point_outside_obstacles(point=target, obstacles=obs_list)
        if reachable:
            target = clamp_point_to_walkboxes(point=target, walkboxes=reachable, reference_start=start)

    p_start = (float(start.x), float(start.y))
    p_end = (float(target.x), float(target.y))
    if math.hypot(p_start[0] - p_end[0], p_start[1] - p_end[1]) < 0.5:
        return [start]

    if len(reachable) >= 2:
        return _find_composite_path(
            start=start,
            target=target,
            p_end=p_end,
            reachable=reachable,
            obstacles=obs_list,
            character_radius=character_radius,
        )

    return _find_single_walkbox_path(
        start=start,
        target=target,
        p_end=p_end,
        single_wb=reachable[0] if reachable else None,
        obstacles=obs_list,
        character_radius=character_radius,
    )
