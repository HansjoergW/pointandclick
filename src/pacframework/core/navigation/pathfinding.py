"""Pathfinding orchestrator coordinating walkbox clamping, obstacle avoidance, and A* navigation."""

from __future__ import annotations

import math
from collections.abc import Sequence

from pacframework.core.navigation.astar import run_astar_search
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.visibility_graph import (
    build_visibility_graph,
    closest_point_on_segment,
    generate_nav_nodes,
    is_line_of_sight_clear,
    smooth_path,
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

    if is_line_of_sight_clear(
        p1=p_start, p2=p_end, walkbox=walkbox, obstacles=obs_list, character_radius=character_radius
    ):
        return [start, target]

    nodes, start_idx, end_idx = generate_nav_nodes(
        start=p_start, end=p_end, walkbox=walkbox, obstacles=obs_list, margin=character_radius
    )
    adj = build_visibility_graph(
        nodes=nodes,
        walkbox=walkbox,
        obstacles=obs_list,
        character_radius=character_radius,
    )
    raw_path = run_astar_search(
        nodes=nodes,
        adj=adj,
        start_idx=start_idx,
        end_idx=end_idx,
    )
    if not raw_path:
        return [start, target]

    return smooth_path(raw_path=raw_path, walkbox=walkbox, obstacles=obs_list, character_radius=character_radius)
