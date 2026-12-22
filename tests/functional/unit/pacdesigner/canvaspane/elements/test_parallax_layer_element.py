"""Unit tests for ParallaxLayerElement proportional scaling and tiling."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import QApplication

from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement
from pacframework.core.navigation.geometry import Point


class TestParallaxLayerElement:
    """Unit tests verifying ParallaxLayerElement scaling, tiling, and protocol behavior."""

    def test_draw_game_pane_scales_non_repeating_layer_proportionally_to_world_height(self, qapp: QApplication) -> None:
        """Non-repeating parallax pixmaps scale proportionally to world_height."""
        _ = qapp
        pixmap = QPixmap(2560, 720)
        element = ParallaxLayerElement(
            element_id="layer:buildings_mid",
            pixmap=pixmap,
            z_index=-10,
            scroll_factor_x=0.5,
            scroll_factor_y=0.0,
            repeat_x=False,
            repeat_y=False,
            world_width=1920.0,
            world_height=360.0,
        )
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        assert painter.drawPixmap.call_count == 1
        target_rect: QRectF = painter.drawPixmap.call_args.args[0]
        assert target_rect.x() == pytest.approx(0.0)
        assert target_rect.y() == pytest.approx(0.0)
        assert target_rect.width() == pytest.approx(1280.0)
        assert target_rect.height() == pytest.approx(360.0)

    def test_draw_game_pane_scales_repeating_layer_and_tiles_across_world_width(self, qapp: QApplication) -> None:
        """Repeating parallax pixmaps scale proportionally to world_height and tile by scaled width."""
        _ = qapp
        pixmap = QPixmap(1280, 720)
        element = ParallaxLayerElement(
            element_id="layer:mountains_far",
            pixmap=pixmap,
            z_index=-20,
            scroll_factor_x=0.2,
            scroll_factor_y=0.0,
            repeat_x=True,
            repeat_y=False,
            world_width=1920.0,
            world_height=360.0,
        )
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        assert painter.drawPixmap.call_count == 3
        drawn_rects: list[QRectF] = [call.args[0] for call in painter.drawPixmap.call_args_list]
        assert [r.x() for r in drawn_rects] == [pytest.approx(0.0), pytest.approx(640.0), pytest.approx(1280.0)]
        for rect in drawn_rects:
            assert rect.width() == pytest.approx(640.0)
            assert rect.height() == pytest.approx(360.0)

    def test_camera_offset_visibility_and_protocol_defaults(self, qapp: QApplication) -> None:
        """ParallaxLayerElement tracks camera offset, visibility, and passive protocol properties."""
        _ = qapp
        pixmap = QPixmap(640, 360)
        element = ParallaxLayerElement(
            element_id="layer:test",
            pixmap=pixmap,
            z_index=-5,
            scroll_factor_x=0.5,
            scroll_factor_y=0.0,
            offset_x=10.0,
            offset_y=20.0,
            world_width=1920.0,
            world_height=360.0,
        )

        element.set_camera_offset(offset=Point(x=200.0, y=100.0))
        origin_x, origin_y = element.compute_world_origin()
        assert origin_x == pytest.approx(110.0)
        assert origin_y == pytest.approx(120.0)

        assert element.id == "layer:test"
        assert element.z_index == -5
        assert element.ground_y == pytest.approx(0.0)
        assert element.is_visible_in_game_pane is True
        assert element.is_visible_in_guide_pane is False
        assert element.is_editable is False

        element.set_visible_in_game_pane(visible=False)
        assert element.is_visible_in_game_pane is False
        painter = MagicMock(spec=QPainter)
        element.draw_game_pane(painter=painter)
        assert painter.drawPixmap.call_count == 0

    @pytest.mark.parametrize(
        ("offset_y", "expected_canvas_y"),
        [
            (30.0, -30.0),
            (-50.0, 50.0),
        ],
    )
    def test_draw_game_pane_projects_offset_y_from_bottom_left_to_top_left(
        self,
        qapp: QApplication,
        offset_y: float,
        expected_canvas_y: float,
    ) -> None:
        """Positive offset_y shifts upward (negative Qt Y) and negative offset_y shifts downward."""
        _ = qapp
        pixmap = QPixmap(640, 360)
        element = ParallaxLayerElement(
            element_id="layer:offset_test",
            pixmap=pixmap,
            z_index=-10,
            scroll_factor_x=1.0,
            scroll_factor_y=1.0,
            offset_x=0.0,
            offset_y=offset_y,
            world_width=1920.0,
            world_height=360.0,
        )
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        assert painter.drawPixmap.call_count == 1
        target_rect: QRectF = painter.drawPixmap.call_args.args[0]
        assert target_rect.y() == pytest.approx(expected_canvas_y)
        assert target_rect.height() == pytest.approx(360.0)

    def test_draw_game_pane_projects_vertical_camera_parallax_to_top_left(self, qapp: QApplication) -> None:
        """Vertical camera parallax shift projects from bottom-left game space to top-left Qt canvas space."""
        _ = qapp
        pixmap = QPixmap(640, 360)
        element = ParallaxLayerElement(
            element_id="layer:cam_parallax",
            pixmap=pixmap,
            z_index=-5,
            scroll_factor_x=1.0,
            scroll_factor_y=0.4,
            offset_x=0.0,
            offset_y=10.0,
            world_width=1920.0,
            world_height=360.0,
        )
        element.set_camera_offset(offset=Point(x=0.0, y=100.0))
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        assert painter.drawPixmap.call_count == 1
        target_rect: QRectF = painter.drawPixmap.call_args.args[0]
        # Game-space origin_y = 100 * (1 - 0.4) + 10 = 70 -> Qt canvas_y = 360 - (70 + 360) = -70
        assert target_rect.y() == pytest.approx(-70.0)

    def test_draw_game_pane_projects_repeating_y_tiles_to_top_left(self, qapp: QApplication) -> None:
        """Repeating vertical parallax tiles project each tile from bottom-left game space to Qt top-left space."""
        _ = qapp
        pixmap = QPixmap(640, 360)
        element = ParallaxLayerElement(
            element_id="layer:repeat_y",
            pixmap=pixmap,
            z_index=-15,
            scroll_factor_x=1.0,
            scroll_factor_y=1.0,
            offset_x=0.0,
            offset_y=30.0,
            repeat_x=False,
            repeat_y=True,
            world_width=640.0,
            world_height=360.0,
        )
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        assert painter.drawPixmap.call_count == 2
        drawn_rects: list[QRectF] = [call.args[0] for call in painter.drawPixmap.call_args_list]
        assert [r.y() for r in drawn_rects] == [pytest.approx(330.0), pytest.approx(-30.0)]

    @pytest.mark.constraint("F-DSN-CANVAS-016-C-006", hash="4be8d")
    def test_draw_game_pane_applies_independent_scale_x_scale_y_and_scaled_tiling(self, qapp: QApplication) -> None:
        """ParallaxLayerElement uses calculate_parallax_layer_size and tiles by scaled (w, h)."""
        _ = qapp
        pixmap = QPixmap(400, 180)
        element = ParallaxLayerElement(
            element_id="layer:scaled",
            pixmap=pixmap,
            z_index=-10,
            scroll_factor_x=1.0,
            scroll_factor_y=1.0,
            offset_x=0.0,
            offset_y=0.0,
            scale_x=0.5,
            scale_y=0.5,
            repeat_x=True,
            repeat_y=True,
            world_width=800.0,
            world_height=360.0,
        )
        painter = MagicMock(spec=QPainter)

        element.draw_game_pane(painter=painter)

        # base_scale = 360 / 180 = 2.0 -> 800 * 0.5 = 400 width, 360 * 0.5 = 180 height
        # 2 horizontal tiles (0, 400) x 2 vertical tiles (0, 180) = 4 tiles
        assert painter.drawPixmap.call_count == 4
        drawn_rects: list[QRectF] = [call.args[0] for call in painter.drawPixmap.call_args_list]
        for rect in drawn_rects:
            assert rect.width() == pytest.approx(400.0)
            assert rect.height() == pytest.approx(180.0)
        assert sorted({round(r.x(), 2) for r in drawn_rects}) == [0.0, 400.0]
        assert sorted({round(r.y(), 2) for r in drawn_rects}) == [0.0, 180.0]
