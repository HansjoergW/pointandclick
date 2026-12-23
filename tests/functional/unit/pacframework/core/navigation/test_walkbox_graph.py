"""Unit tests for multi-walkbox connectivity, connected components, clamping, and union LOS."""

import pytest

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.walkbox_graph import (
    clamp_point_to_walkboxes,
    find_connected_component_indices,
    find_walkbox_connections,
    is_segment_in_walkbox_union,
)


def _rect(x0: float, y0: float, x1: float, y1: float) -> Polygon:
    """Create a rectangular Polygon from bottom-left (x0, y0) to top-right (x1, y1)."""
    return Polygon(
        vertices=[
            Point(x=x0, y=y0),
            Point(x=x1, y=y0),
            Point(x=x1, y=y1),
            Point(x=x0, y=y1),
        ]
    )


class TestWalkboxGraph:
    """Tests for multi-walkbox geometric connectivity and clamping."""

    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-004", hash="64889")
    def test_overlapping_and_edge_touching_polygons_connect_while_vertex_kissing_does_not(self) -> None:
        """Interior overlap and positive-length shared edges connect; single-vertex touches do not."""
        main = _rect(0, 0, 100, 50)
        overlapping_alcove = _rect(40, 30, 80, 90)
        edge_touching = _rect(100, 0, 160, 50)
        vertex_kissing = _rect(160, 50, 220, 100)  # Touches edge_touching only at (160, 50)
        island = _rect(300, 0, 400, 50)

        conns = find_walkbox_connections(walkboxes=[main, overlapping_alcove, edge_touching, vertex_kissing, island])
        pairs = {(c.index_a, c.index_b) for c in conns}

        assert (0, 1) in pairs
        assert (0, 2) in pairs
        assert (2, 3) not in pairs
        assert (0, 4) not in pairs

        # Overlap connection carries overlap polygon; edge-touching carries shared edge
        conn_overlap = next(c for c in conns if (c.index_a, c.index_b) == (0, 1))
        assert len(conn_overlap.overlap_polygon) >= 4
        conn_edge = next(c for c in conns if (c.index_a, c.index_b) == (0, 2))
        assert len(conn_edge.shared_edges) == 1

    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-004", hash="64889")
    def test_connected_component_snaps_out_of_bounds_start_and_clamps_disconnected_island_target(self) -> None:
        """Start outside active walkboxes snaps to nearest walkbox; island targets clamp to reachable component."""
        left = _rect(0, 0, 100, 50)
        bridge_connected = _rect(100, 0, 150, 50)
        far_island = _rect(300, 0, 400, 50)
        walkboxes = [left, bridge_connected, far_island]

        # Start slightly outside 'left' -> snaps to left -> reaches {0, 1}
        comp = find_connected_component_indices(start=Point(x=-10, y=25), walkboxes=walkboxes)
        assert comp == [0, 1]

        # Target inside disconnected far_island -> clamps to right edge of bridge_connected (x=150)
        clamped = clamp_point_to_walkboxes(
            point=Point(x=350, y=25),
            walkboxes=walkboxes,
            reference_start=Point(x=20, y=25),
        )
        assert clamped.x == 150
        assert clamped.y == 25

    def test_is_segment_in_walkbox_union_across_shared_edge_and_gap(self) -> None:
        """Straight segment crossing shared edge stays inside union; crossing an empty gap fails."""
        left = [(0.0, 0.0), (100.0, 0.0), (100.0, 50.0), (0.0, 50.0)]
        right = [(100.0, 0.0), (200.0, 0.0), (200.0, 50.0), (100.0, 50.0)]
        gap_right = [(120.0, 0.0), (200.0, 0.0), (200.0, 50.0), (120.0, 50.0)]

        assert is_segment_in_walkbox_union(p1=(10.0, 25.0), p2=(190.0, 25.0), walkbox_verts_list=[left, right])
        assert not is_segment_in_walkbox_union(p1=(10.0, 25.0), p2=(190.0, 25.0), walkbox_verts_list=[left, gap_right])
