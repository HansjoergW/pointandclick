"""Tests for pathfinding edge cases, including degenerate start == end scenarios."""

import pytest

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path


@pytest.mark.core
class TestPathfindingEdgeCases:
    """Test suite for boundary conditions and edge cases in the A* pathfinder."""

    @pytest.fixture
    def standard_walkbox(self) -> Polygon:
        return Polygon(
            vertices=[
                Point(x=40, y=30),
                Point(x=620, y=30),
                Point(x=620, y=80),
                Point(x=210, y=80),
                Point(x=210, y=115),
                Point(x=175, y=115),
                Point(x=150, y=80),
                Point(x=40, y=80),
            ]
        )

    def test_start_equals_end_inside_walkbox(self, standard_walkbox: Polygon) -> None:
        """When player is at (472, 80) and target is (472, 80), should return [start] without moving."""
        start = Point(x=472, y=80)
        end = Point(x=472, y=80)
        path = find_path(start=start, end=end, walkboxes=[standard_walkbox])
        assert len(path) == 1
        assert path[0].x == 472
        assert path[0].y == 80

    def test_target_outside_walkbox_clamped_to_current_start(self, standard_walkbox: Polygon) -> None:
        """When player is at (472, 80) and target is (472, 120) which clamps to (472, 80), should return [start]."""
        start = Point(x=472, y=80)
        end = Point(x=472, y=120)  # Door walk_to above walkbox
        path = find_path(start=start, end=end, walkboxes=[standard_walkbox])
        assert len(path) == 1
        assert path[0].x == 472
        assert path[0].y == 80

    def test_normal_path_to_door(self, standard_walkbox: Polygon) -> None:
        """When player is at (261, 51) and target is door (472, 120), path goes directly to (472, 80)."""
        start = Point(x=261, y=51)
        end = Point(x=472, y=120)
        path = find_path(start=start, end=end, walkboxes=[standard_walkbox])
        assert len(path) == 2
        assert path[0].x == 261
        assert path[0].y == 51
        assert path[1].x == 472
        assert path[1].y == 80
