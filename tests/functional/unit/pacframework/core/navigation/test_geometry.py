from pacframework.core.navigation.geometry import BoundingBox, Dimension, Point, Polygon


def test_point_parsing_and_tuple():
    p1 = Point(x=10.5, y=20.5)
    assert p1.to_tuple() == (10.5, 20.5)
    assert p1.to_int_tuple() == (10, 20) or p1.to_int_tuple() == (11, 21) or p1.to_int_tuple() == (10, 20)

    p2 = Point.model_validate([30, 40])
    assert p2.x == 30.0
    assert p2.y == 40.0


def test_point_math_operations():
    p1 = Point(x=0.0, y=0.0)
    p2 = Point(x=3.0, y=4.0)
    assert p1.distance_to(other=p2) == 5.0

    p_add = p1 + p2
    assert p_add.x == 3.0
    assert p_add.y == 4.0

    p_sub = p2 - Point(x=1.0, y=1.0)
    assert p_sub.x == 2.0
    assert p_sub.y == 3.0

    p_scale = p2.scale(factor=2.0)
    assert p_scale.x == 6.0
    assert p_scale.y == 8.0

    p_lerp = p1.lerp(target=p2, t=0.5)
    assert p_lerp.x == 1.5
    assert p_lerp.y == 2.0


def test_dimension_properties_and_parsing():
    d1 = Dimension(width=1920.0, height=1080.0)
    assert d1.area == 1920.0 * 1080.0
    assert abs(d1.aspect_ratio - (16.0 / 9.0)) < 1e-4
    assert d1.to_tuple() == (1920.0, 1080.0)
    assert d1.to_int_tuple() == (1920, 1080)

    d2 = Dimension.model_validate([100, 50])
    assert d2.width == 100.0
    assert d2.height == 50.0

    d_scaled = d2.scale(factor=1.5)
    assert d_scaled.width == 150.0
    assert d_scaled.height == 75.0


def test_polygon_inside():
    poly = Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=0), Point(x=100, y=100), Point(x=0, y=100)])
    assert poly.inside(target_point=Point(x=50, y=50)) is True
    assert poly.inside(target_point=Point(x=150, y=50)) is False


def test_bounding_box():
    bbox = BoundingBox(bottom_left=Point(x=10, y=10), top_right=Point(x=50, y=70))
    assert bbox.bottom_left.x == 10
    assert bbox.top_right.x == 50
    assert bbox.width == 40.0
    assert bbox.height == 60.0
    assert bbox.dimension.width == 40.0
    assert bbox.dimension.height == 60.0
    assert bbox.center.x == 30.0
    assert bbox.center.y == 40.0
    assert bbox.contains(point=Point(x=30, y=40)) is True
    assert bbox.contains(point=Point(x=5, y=40)) is False
