"""A* search routing algorithm and path reconstruction for navigation graphs."""

from __future__ import annotations

import heapq
import math
from collections.abc import Sequence


def reconstruct_path(
    *,
    came_from: dict[int, int],
    end_idx: int,
    nodes: Sequence[tuple[float, float]],
) -> list[tuple[float, float]]:
    """Reconstruct coordinate path from predecessor mapping.

    Args:
        came_from: Mapping of node index to predecessor node index.
        end_idx: Index of the goal node.
        nodes: Sequence of node coordinates (x, y).

    Returns:
        List of coordinates forming the reconstructed path from start to end.
    """
    curr_idx = end_idx
    path_indices = [curr_idx]
    while curr_idx in came_from:
        curr_idx = came_from[curr_idx]
        path_indices.append(curr_idx)
    path_indices.reverse()
    return [nodes[i] for i in path_indices]


def run_astar_search(
    *,
    nodes: Sequence[tuple[float, float]],
    adj: Sequence[Sequence[tuple[int, float]]],
    start_idx: int = 0,
    end_idx: int = 1,
) -> list[tuple[float, float]] | None:
    """Run A* search over an adjacency graph with Euclidean distance heuristic.

    Args:
        nodes: Sequence of candidate coordinates (x, y).
        adj: Adjacency list where adj[i] contains tuples of (neighbor_idx, edge_cost).
        start_idx: Index of start node in nodes.
        end_idx: Index of destination node in nodes.

    Returns:
        List of coordinates from start to end if a path is found, otherwise None.
    """
    if start_idx == end_idx:
        return [nodes[start_idx]]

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

    return reconstruct_path(came_from=came_from, end_idx=end_idx, nodes=nodes) if found else None
