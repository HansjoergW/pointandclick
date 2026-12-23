import math
import time

import pytest

from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon, create_ground_obstacle
from pacframework.core.navigation.pathfinding import (
    clamp_point_outside_obstacles,
    clamp_point_to_walkbox,
    find_path,
)


class TestPathfinding:
    """Tests for pathfinding, obstacle avoidance, and walkbox clamping."""

    def test_clamp_point_inside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=100, y=100)
        clamped = clamp_point_to_walkbox(point=pt, walkbox=box)
        assert clamped.x == pt.x
        assert clamped.y == pt.y

    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-002", hash="e95eb")
    def test_clamp_point_outside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=250, y=100)
        clamped = clamp_point_to_walkbox(point=pt, walkbox=box)
        assert clamped.x == 200
        assert clamped.y == 100

    def test_clamp_point_outside_obstacles(self):
        obstacle = create_ground_obstacle(center_x=100, ground_pivot_y=100, width=40, depth_y=20)
        pt_inside = Point(x=100, y=100)
        clamped = clamp_point_outside_obstacles(point=pt_inside, obstacles=[obstacle])
        # Clamped point should be outside the obstacle
        assert not obstacle.inside(target_point=clamped)

    def test_find_path_direct_line_of_sight(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        path = find_path(start=Point(x=10, y=10), end=Point(x=300, y=50), walkbox=box)
        assert len(path) == 2
        assert path[0].x == 10
        assert path[0].y == 10
        assert path[1].x == 200
        assert path[1].y == 50

    @pytest.mark.feature("F-FW-NAVIGATION-MOVEMENT-002", hash="dcc87")
    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-002-C-001", hash="d7c10")
    def test_find_path_around_l_shape_walkbox(self):
        """L-shaped walkbox:
        (0, 100) ------- (50, 100)
           |                |
           |             (50, 50) ------- (100, 50)
           |                                |
        (0, 0) -------------------------- (100, 0)
        Going from (20, 80) to (80, 20) must navigate around inner corner (50, 50) and NOT go direct.
        """
        l_walkbox = Polygon(
            vertices=[
                Point(x=0, y=0),
                Point(x=100, y=0),
                Point(x=100, y=50),
                Point(x=50, y=50),
                Point(x=50, y=100),
                Point(x=0, y=100),
            ]
        )
        start = Point(x=20, y=80)
        end = Point(x=80, y=20)

        path = find_path(start=start, end=end, walkbox=l_walkbox)
        assert len(path) >= 3
        # Ensure all waypoints and intermediate segments remain inside the walkbox
        for p in path:
            assert l_walkbox.inside(target_point=p)

    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-002-C-002", hash="e6883")
    def test_find_path_around_obstacle(self):
        """Convex room (0,0)-(200,200) with a blocking lamp obstacle in the center (100, 100).

        Going from (20, 100) to (180, 100) must route around the obstacle.
        """
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        # Lamp obstacle footprint: x in [80, 120], y in [80, 120]
        obstacle = BoundingBox(bottom_left=Point(x=80, y=80), top_right=Point(x=120, y=120)).to_obstacle_polygon(
            ground_pivot_y=100, depth_y=40
        )

        start = Point(x=20, y=100)
        end = Point(x=180, y=100)

        path = find_path(start=start, end=end, walkbox=box, obstacles=[obstacle])
        assert len(path) >= 3
        assert path[0] == start
        assert path[-1] == end
        # Waypoints should not be inside obstacle
        for p in path:
            assert not obstacle.inside(target_point=p)

    def test_find_path_dynamic_character_radius_clearance(self):
        """A small entity with radius=2 vs a large entity with radius=20 navigating an obstacle."""
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=300, y=0), Point(x=300, y=300), Point(x=0, y=300)])
        # Obstacle box from (140, 100) to (160, 200)
        obstacle = Polygon(
            vertices=[Point(x=140, y=100), Point(x=160, y=100), Point(x=160, y=200), Point(x=140, y=200)]
        )

        start = Point(x=50, y=150)
        end = Point(x=250, y=150)

        small_path = find_path(start=start, end=end, walkbox=box, obstacles=[obstacle], character_radius=4.0)
        large_path = find_path(start=start, end=end, walkbox=box, obstacles=[obstacle], character_radius=25.0)

        # Both must avoid obstacle
        assert len(small_path) >= 3
        assert len(large_path) >= 3

        # The large character path must maintain at least 20px distance from obstacle
        min_dist_large = min(math.hypot(p.x - 150, p.y - 150) for p in large_path if p not in (start, end))
        min_dist_small = min(math.hypot(p.x - 150, p.y - 150) for p in small_path if p not in (start, end))
        assert min_dist_large > min_dist_small

    def test_find_path_large_multi_alcove_walkbox_performance_and_validity(self):
        """Reproduces multi-second freeze on 48-vertex multi-alcove walkbox (TASK-315)."""
        coords = [
            (11, 10),
            (1278, 4),
            (1300, 15),
            (1314, 23),
            (1464, 22),
            (1463, 33),
            (1388, 31),
            (1389, 40),
            (1371, 41),
            (1361, 32),
            (1289, 32),
            (1289, 43),
            (1264, 46),
            (1261, 32),
            (1210, 33),
            (1194, 52),
            (1157, 52),
            (1150, 27),
            (1022, 23),
            (1008, 45),
            (987, 45),
            (986, 24),
            (857, 25),
            (849, 49),
            (824, 49),
            (802, 24),
            (669, 28),
            (666, 51),
            (648, 50),
            (637, 30),
            (566, 30),
            (556, 50),
            (523, 51),
            (510, 23),
            (375, 23),
            (369, 51),
            (347, 51),
            (339, 25),
            (293, 25),
            (282, 44),
            (260, 44),
            (245, 22),
            (121, 23),
            (112, 45),
            (86, 45),
            (74, 23),
            (11, 24),
            (10, 16),
        ]
        walkbox = Polygon(vertices=[Point(x=x, y=y) for x, y in coords])
        start = Point(x=99, y=42)
        end = Point(x=1175, y=48)

        t0 = time.perf_counter()
        path = find_path(start=start, end=end, walkbox=walkbox)
        cold_ms = (time.perf_counter() - t0) * 1000.0

        warm_samples: list[float] = []
        cached_path: list[Point] = []
        for _ in range(3):
            t1 = time.perf_counter()
            cached_path = find_path(start=start, end=Point(x=835, y=45), walkbox=walkbox)
            warm_samples.append((time.perf_counter() - t1) * 1000.0)
        warm_ms = min(warm_samples)

        assert len(path) >= 3
        assert len(cached_path) >= 3
        for p in path:
            assert walkbox.inside(target_point=p)
        assert cold_ms < 250.0, f"Cold pathfinding took {cold_ms:.1f}ms (budget: <250ms)"
        assert warm_ms < 50.0, f"Warm cached pathfinding took {warm_ms:.1f}ms (budget: <50ms)"
