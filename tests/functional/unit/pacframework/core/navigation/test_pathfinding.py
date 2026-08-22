from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import clamp_point_to_walkbox, find_path


class TestPathfinding:
    """Tests for pathfinding and walkbox clamping."""

    def test_clamp_point_inside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=100, y=100)
        clamped = clamp_point_to_walkbox(pt, box)
        assert clamped.x == pt.x
        assert clamped.y == pt.y

    def test_clamp_point_outside(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        pt = Point(x=250, y=100)
        clamped = clamp_point_to_walkbox(pt, box)
        assert clamped.x == 200
        assert clamped.y == 100

    def test_find_path(self):
        box = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
        path = find_path(Point(x=10, y=10), Point(x=300, y=50), box)
        assert len(path) == 2
        assert path[0].x == 10
        assert path[0].y == 10
        assert path[1].x == 200
        assert path[1].y == 50
