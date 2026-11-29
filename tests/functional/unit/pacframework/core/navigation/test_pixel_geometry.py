"""Unit tests for discrete virtual-pixel geometry Value Objects (DR-007)."""

import pytest
from pydantic import ValidationError

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon


class TestPixelPoint:
    """Tests for PixelPoint integer validation and runtime conversion."""

    def test_accepts_integers_and_whole_number_floats(self) -> None:
        p1 = PixelPoint(x=10, y=20)
        assert p1.x == 10
        assert p1.y == 20
        assert p1.to_tuple() == (10, 20)

        p2 = PixelPoint.model_validate([65.0, 110.0])
        assert p2.x == 65
        assert p2.y == 110
        assert isinstance(p2.x, int)
        assert isinstance(p2.y, int)

    def test_rejects_fractional_floats_and_booleans(self) -> None:
        with pytest.raises(ValidationError):
            PixelPoint.model_validate({"x": 12.5, "y": 20})

        with pytest.raises(ValidationError):
            PixelPoint.model_validate([10, 20.25])

        with pytest.raises(ValidationError):
            PixelPoint.model_validate({"x": True, "y": 0})

    @pytest.mark.feature("F-FW-NAVIGATION-MOVEMENT-001", hash="bcbf3")
    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-001", hash="dad1f")
    def test_point_conversions_and_arithmetic(self) -> None:
        pp = PixelPoint(x=320, y=140)
        pt = pp.to_point()
        assert pt == Point(x=320.0, y=140.0)
        assert PixelPoint.from_point(point=Point(x=320.6, y=139.4)) == PixelPoint(x=321, y=139)

        assert pp + PixelPoint(x=10, y=-5) == PixelPoint(x=330, y=135)
        assert pp - PixelPoint(x=20, y=40) == PixelPoint(x=300, y=100)


class TestPixelPolygon:
    """Tests for PixelPolygon coercion, containment, and runtime Polygon conversion."""

    def test_coerces_coordinate_list_and_checks_inside(self) -> None:
        poly = PixelPolygon.model_validate([[0, 0], [100, 0], [100, 100], [0, 100]])
        assert poly.to_tuples() == [(0, 0), (100, 0), (100, 100), (0, 100)]
        assert poly.inside(target_point=PixelPoint(x=50, y=50)) is True
        assert poly.inside(target_point=Point(x=50.5, y=50.5)) is True
        assert poly.inside(target_point=Point(x=150.0, y=50.0)) is False

        runtime_poly = poly.to_polygon()
        assert len(runtime_poly.vertices) == 4
        assert runtime_poly.vertices[1] == Point(x=100.0, y=0.0)

    def test_rejects_fractional_vertex(self) -> None:
        with pytest.raises(ValidationError):
            PixelPolygon.model_validate([[0, 0], [100.5, 0], [100, 100]])


class TestPixelBoundingBox:
    """Tests for PixelBoundingBox properties, coercion, and conversions."""

    def test_properties_and_conversions(self) -> None:
        bbox = PixelBoundingBox.model_validate([[10, 20], [50, 100]])
        assert bbox.width == 40
        assert bbox.height == 80
        assert bbox.center == Point(x=30.0, y=60.0)
        assert bbox.contains(point=PixelPoint(x=30, y=60)) is True
        assert bbox.contains(point=Point(x=5.0, y=60.0)) is False

        runtime_bbox = bbox.to_bounding_box()
        assert runtime_bbox.bottom_left == Point(x=10.0, y=20.0)
        assert runtime_bbox.top_right == Point(x=50.0, y=100.0)

        obstacle = bbox.to_obstacle_polygon(ground_pivot_y=20.0, depth_y=6.0)
        assert len(obstacle.vertices) == 4

    def test_rejects_fractional_corner(self) -> None:
        with pytest.raises(ValidationError):
            PixelBoundingBox.model_validate([[10.5, 20], [50, 100]])
