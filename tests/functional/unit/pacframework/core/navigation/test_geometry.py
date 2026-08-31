from pacframework.core.navigation.geometry import BoundingBox, Point, Polygon


def test_point_parsing_and_tuple():
    p1 = Point(x=10, y=20)
    assert p1.to_tuple() == (10, 20)

    p2 = Point.model_validate([30, 40])
    assert p2.x == 30
    assert p2.y == 40


def test_polygon_inside():
    poly = Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=100), Point(x=0, y=100)])
    assert poly.inside(target_point=Point(x=50, y=50)) is True
    assert poly.inside(target_point=Point(x=150, y=50)) is False


def test_bounding_box():
    bbox = BoundingBox(bottom_left=Point(x=10, y=10), top_right=Point(x=50, y=50))
    assert bbox.bottom_left.x == 10
    assert bbox.top_right.x == 50
