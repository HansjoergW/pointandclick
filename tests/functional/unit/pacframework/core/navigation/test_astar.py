"""Unit tests for A* navigation search and path reconstruction."""

from pacframework.core.navigation.astar import reconstruct_path, run_astar_search


def test_reconstruct_path() -> None:
    """Verifies path reconstruction from predecessor index mapping."""
    nodes = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    came_from = {1: 0, 2: 1}

    path = reconstruct_path(came_from=came_from, end_idx=2, nodes=nodes)

    assert path == [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]


def test_astar_search_same_start_and_end() -> None:
    """Verifies that search returns single-node path when start equals end."""
    nodes = [(5.0, 5.0), (10.0, 10.0)]
    adj: list[list[tuple[int, float]]] = [[], []]

    path = run_astar_search(nodes=nodes, adj=adj, start_idx=0, end_idx=0)

    assert path == [(5.0, 5.0)]


def test_astar_search_direct_edge() -> None:
    """Verifies A* finding direct connected edge."""
    nodes = [(0.0, 0.0), (10.0, 0.0)]
    adj = [[(1, 10.0)], [(0, 10.0)]]

    path = run_astar_search(nodes=nodes, adj=adj, start_idx=0, end_idx=1)

    assert path == [(0.0, 0.0), (10.0, 0.0)]


def test_astar_search_multi_hop_shortest_path() -> None:
    """Verifies A* choosing shortest multi-hop route over higher cost alternative."""
    nodes = [
        (0.0, 0.0),  # 0
        (5.0, 0.0),  # 1
        (10.0, 0.0),  # 2
        (0.0, 10.0),  # 3 (detour)
    ]
    adj = [
        [(1, 5.0), (3, 20.0)],  # 0 -> 1 (5) or 3 (20)
        [(0, 5.0), (2, 5.0)],  # 1 -> 2 (5)
        [(1, 5.0), (3, 20.0)],  # 2
        [(0, 20.0), (2, 20.0)],  # 3
    ]

    path = run_astar_search(nodes=nodes, adj=adj, start_idx=0, end_idx=2)

    assert path == [(0.0, 0.0), (5.0, 0.0), (10.0, 0.0)]


def test_astar_search_unreachable_target() -> None:
    """Verifies that search returns None when destination is unreachable."""
    nodes = [(0.0, 0.0), (10.0, 0.0), (20.0, 20.0)]
    adj = [[(1, 10.0)], [(0, 10.0)], []]  # Node 2 has no edges

    path = run_astar_search(nodes=nodes, adj=adj, start_idx=0, end_idx=2)

    assert path is None
