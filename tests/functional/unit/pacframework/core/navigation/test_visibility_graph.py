"""Unit tests for visibility graph construction, line-of-sight checks, and path smoothing."""

import pytest

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.visibility_graph import (
    build_visibility_graph,
    closest_point_on_segment,
    generate_nav_nodes,
    is_line_of_sight_clear,
    point_inside_polygon,
    segments_intersect,
    smooth_path,
)


def test_closest_point_on_segment() -> None:
    """Verifies finding the closest point on segment AB."""
    # Degenerate zero-length segment
    assert closest_point_on_segment(pt=(5.0, 5.0), seg_start=(2.0, 2.0), seg_end=(2.0, 2.0)) == (2.0, 2.0)

    # Clamping before start
    assert closest_point_on_segment(pt=(0.0, 0.0), seg_start=(10.0, 10.0), seg_end=(20.0, 10.0)) == (10.0, 10.0)

    # Clamping after end
    assert closest_point_on_segment(pt=(30.0, 10.0), seg_start=(10.0, 10.0), seg_end=(20.0, 10.0)) == (20.0, 10.0)

    # Projection onto segment midpoint
    assert closest_point_on_segment(pt=(15.0, 20.0), seg_start=(10.0, 10.0), seg_end=(20.0, 10.0)) == (15.0, 10.0)


def test_segments_intersect() -> None:
    """Verifies strict line segment intersection."""
    # Crossing segments (X shape)
    assert segments_intersect(p1=(0.0, 0.0), p2=(10.0, 10.0), p3=(0.0, 10.0), p4=(10.0, 0.0)) is True

    # Parallel disjoint segments
    assert segments_intersect(p1=(0.0, 0.0), p2=(10.0, 0.0), p3=(0.0, 5.0), p4=(10.0, 5.0)) is False

    # Collinear non-overlapping
    assert segments_intersect(p1=(0.0, 0.0), p2=(5.0, 0.0), p3=(10.0, 0.0), p4=(15.0, 0.0)) is False


def test_point_inside_polygon() -> None:
    """Verifies ray casting point-in-polygon containment."""
    square = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]

    # Degenerate polygon (< 3 vertices returns True)
    assert point_inside_polygon(px=10.0, py=10.0, vertices=[(0.0, 0.0), (10.0, 10.0)]) is True

    # Inside
    assert point_inside_polygon(px=50.0, py=50.0, vertices=square) is True

    # Outside
    assert point_inside_polygon(px=150.0, py=50.0, vertices=square) is False


def test_is_line_of_sight_clear_with_walkbox_and_obstacle() -> None:
    """Verifies line-of-sight checking against walkbox boundaries and obstacle polygons."""
    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    obstacle = Polygon(vertices=[Point(x=80, y=80), Point(x=120, y=80), Point(x=120, y=120), Point(x=80, y=120)])

    # Direct line crossing obstacle is blocked
    assert (
        is_line_of_sight_clear(
            p1=(20.0, 100.0),
            p2=(180.0, 100.0),
            walkbox=walkbox,
            obstacles=[obstacle],
            character_radius=0.0,
        )
        is False
    )

    # Line avoiding obstacle is clear
    assert (
        is_line_of_sight_clear(
            p1=(20.0, 20.0),
            p2=(180.0, 20.0),
            walkbox=walkbox,
            obstacles=[obstacle],
            character_radius=0.0,
        )
        is True
    )

    # Same points check
    assert (
        is_line_of_sight_clear(
            p1=(50.0, 50.0),
            p2=(50.0, 50.0),
            walkbox=walkbox,
            obstacles=[obstacle],
            character_radius=0.0,
        )
        is True
    )


def test_generate_nav_nodes_and_build_visibility_graph() -> None:
    """Verifies candidate navigation node generation and visibility graph adjacency matrix creation."""
    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=100), Point(x=0, y=100)])
    obstacle = Polygon(vertices=[Point(x=40, y=40), Point(x=60, y=40), Point(x=60, y=60), Point(x=40, y=60)])

    nodes, start_idx, end_idx = generate_nav_nodes(
        start=(10.0, 50.0),
        end=(90.0, 50.0),
        walkbox=walkbox,
        obstacles=[obstacle],
        margin=10.0,
    )

    assert start_idx == 0
    assert end_idx == 1
    assert len(nodes) > 2

    adj = build_visibility_graph(
        nodes=nodes,
        walkbox=walkbox,
        obstacles=[obstacle],
        character_radius=0.0,
    )

    assert len(adj) == len(nodes)
    # Start (node 0) and End (node 1) cannot see each other directly due to obstacle
    node_0_neighbors = [neighbor for neighbor, _ in adj[0]]
    assert 1 not in node_0_neighbors


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-002-C-003", hash="aa733")
def test_smooth_path() -> None:
    """Verifies ray-casting path smoothing simplifications."""
    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    # A piecewise path that has redundant collinear or unobstructed intermediate points
    raw_path = [(10.0, 10.0), (30.0, 10.0), (60.0, 10.0), (100.0, 10.0)]

    smoothed = smooth_path(
        raw_path=raw_path,
        walkbox=walkbox,
        obstacles=[],
        character_radius=0.0,
    )

    # Intermediate points should be skipped since direct line of sight from (10, 10) to (100, 10) is clear
    assert len(smoothed) == 2
    assert smoothed[0] == Point(x=10, y=10)
    assert smoothed[1] == Point(x=100, y=10)
