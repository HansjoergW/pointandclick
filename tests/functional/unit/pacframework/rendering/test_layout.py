"""Unit tests for canonical layout geometry calculations (pacframework.rendering.layout)."""

from __future__ import annotations

import pytest

from pacframework.rendering.layout import (
    calculate_drawbox_rect,
    calculate_entity_shadow_rect,
    calculate_entity_sprite_rect,
    calculate_parallax_layer_size,
    project_bottom_left_to_top_left,
)


class TestCalculateEntitySpriteRect:
    """Test suite for calculate_entity_sprite_rect."""

    def test_basic_sprite_rect_centered_at_pivot(self) -> None:
        """Verify sprite is horizontally centered at x and starts at ground y."""
        draw_x, draw_y, draw_w, draw_h = calculate_entity_sprite_rect(
            x=100.0,
            y=50.0,
            frame_width=64.0,
            frame_height=64.0,
            scale=1.0,
            anchor_offset_y=0.0,
            elevation=0.0,
            render_y_offset=0.0,
        )
        assert draw_x == pytest.approx(100.0 - 32.0)
        assert draw_y == pytest.approx(50.0)
        assert draw_w == pytest.approx(64.0)
        assert draw_h == pytest.approx(64.0)

    def test_scaled_sprite_rect(self) -> None:
        """Verify sprite dimensions scale and horizontal centering preserves pivot."""
        draw_x, draw_y, draw_w, draw_h = calculate_entity_sprite_rect(
            x=200.0,
            y=120.0,
            frame_width=32.0,
            frame_height=48.0,
            scale=1.5,
            anchor_offset_y=0.0,
            elevation=0.0,
            render_y_offset=0.0,
        )
        assert draw_w == pytest.approx(48.0)
        assert draw_h == pytest.approx(72.0)
        assert draw_x == pytest.approx(200.0 - 24.0)
        assert draw_y == pytest.approx(120.0)

    @pytest.mark.feature("F-FW-SCENE-RENDERING-006", hash="bb574")
    @pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-001", hash="1055b")
    def test_anchor_offset_y_scaled_and_elevation_unscaled(self) -> None:
        """Verify anchor_offset_y scales with scale while elevation and dynamic drift remain unscaled."""
        draw_x, draw_y, draw_w, draw_h = calculate_entity_sprite_rect(
            x=150.0,
            y=80.0,
            frame_width=64.0,
            frame_height=64.0,
            scale=2.0,
            anchor_offset_y=10.0,
            elevation=35.0,
            render_y_offset=5.0,
        )
        assert draw_w == pytest.approx(128.0)
        assert draw_h == pytest.approx(128.0)
        assert draw_x == pytest.approx(150.0 - 64.0)
        # draw_y = 80 + 35 + 5 - (10 * 2.0) = 100
        assert draw_y == pytest.approx(100.0)


class TestCalculateEntityShadowRect:
    """Test suite for calculate_entity_shadow_rect."""

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-002", hash="317f1")
    def test_shadow_rect_dimensions_and_centering(self) -> None:
        """Verify drop shadow dimensions scale with radius and are centered at ground pivot."""
        shadow_x, shadow_y, shadow_w, shadow_h = calculate_entity_shadow_rect(
            x=100.0,
            y=60.0,
            radius=15.0,
            scale_factor=1.0,
        )
        expected_w = 15.0 * 2.2
        expected_h = 15.0 * 0.7
        assert shadow_w == pytest.approx(expected_w)
        assert shadow_h == pytest.approx(expected_h)
        assert shadow_x == pytest.approx(100.0 - expected_w / 2.0)
        assert shadow_y == pytest.approx(60.0 - expected_h / 2.0)

    def test_shadow_rect_perspective_scaling(self) -> None:
        """Verify perspective scale factor scales width and height proportionally."""
        shadow_x, shadow_y, shadow_w, shadow_h = calculate_entity_shadow_rect(
            x=250.0,
            y=180.0,
            radius=20.0,
            scale_factor=0.75,
        )
        expected_w = 20.0 * 2.2 * 0.75
        expected_h = 20.0 * 0.7 * 0.75
        assert shadow_w == pytest.approx(expected_w)
        assert shadow_h == pytest.approx(expected_h)
        assert shadow_x == pytest.approx(250.0 - expected_w / 2.0)
        assert shadow_y == pytest.approx(180.0 - expected_h / 2.0)


class TestCalculateDrawboxRect:
    """Test suite for calculate_drawbox_rect."""

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-003", hash="572d9")
    def test_drawbox_bounds_and_ground_pivot(self) -> None:
        """Verify drawbox rectangle and bottom-center ground pivot."""
        draw_x, draw_y, width, height, pivot_x, pivot_y = calculate_drawbox_rect(
            bottom_left_x=120.0,
            bottom_left_y=45.0,
            top_right_x=220.0,
            top_right_y=195.0,
        )
        assert draw_x == pytest.approx(120.0)
        assert draw_y == pytest.approx(45.0)
        assert width == pytest.approx(100.0)
        assert height == pytest.approx(150.0)
        assert pivot_x == pytest.approx(170.0)
        assert pivot_y == pytest.approx(45.0)

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-003", hash="572d9")
    def test_drawbox_anchor_offset_y_and_elevation(self) -> None:
        """Verify elevation shifts draw_y vertically while anchor_offset_y shifts pivot_y."""
        draw_x, draw_y, width, height, pivot_x, pivot_y = calculate_drawbox_rect(
            bottom_left_x=120.0,
            bottom_left_y=45.0,
            top_right_x=220.0,
            top_right_y=195.0,
            anchor_offset_y=10.0,
            elevation=25.0,
        )
        assert draw_x == pytest.approx(120.0)
        assert draw_y == pytest.approx(70.0)
        assert width == pytest.approx(100.0)
        assert height == pytest.approx(150.0)
        assert pivot_x == pytest.approx(170.0)
        assert pivot_y == pytest.approx(55.0)


class TestProjectBottomLeftToTopLeft:
    """Test suite for project_bottom_left_to_top_left."""

    def test_canvas_inversion_at_bottom_origin(self) -> None:
        """Verify bottom-left game space maps deterministically to top-left canvas."""
        canvas_x, canvas_y, w, h = project_bottom_left_to_top_left(
            x=50.0,
            y=0.0,
            width=100.0,
            height=80.0,
            scene_height=600.0,
        )
        assert canvas_x == pytest.approx(50.0)
        # bottom y=0 means top edge is at y+h=80. canvas_y = 600 - 80 = 520
        assert canvas_y == pytest.approx(520.0)
        assert w == pytest.approx(100.0)
        assert h == pytest.approx(80.0)

    def test_canvas_inversion_at_top_of_scene(self) -> None:
        """Verify an object at top of game scene (y=500, h=100 in 600px scene) sits at canvas y=0."""
        canvas_x, canvas_y, w, h = project_bottom_left_to_top_left(
            x=200.0,
            y=500.0,
            width=50.0,
            height=100.0,
            scene_height=600.0,
        )
        assert canvas_x == pytest.approx(200.0)
        # 600 - (500 + 100) = 0
        assert canvas_y == pytest.approx(0.0)
        assert w == pytest.approx(50.0)
        assert h == pytest.approx(100.0)


class TestCalculateParallaxLayerSize:
    """Test suite for calculate_parallax_layer_size."""

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-004", hash="58291")
    def test_proportional_fit_and_independent_axis_scaling(self) -> None:
        """Verify target_height fit followed by independent scale_x and scale_y multipliers."""
        # 200x100 fitted to target_height=400 -> base_scale=4.0 -> 800x400
        w_default, h_default = calculate_parallax_layer_size(
            texture_width=200.0,
            texture_height=100.0,
            target_height=400.0,
        )
        assert w_default == pytest.approx(800.0)
        assert h_default == pytest.approx(400.0)

        # With scale_x=1.5, scale_y=0.5 -> 1200x200
        w_scaled, h_scaled = calculate_parallax_layer_size(
            texture_width=200.0,
            texture_height=100.0,
            target_height=400.0,
            scale_x=1.5,
            scale_y=0.5,
        )
        assert w_scaled == pytest.approx(1200.0)
        assert h_scaled == pytest.approx(200.0)

    def test_non_positive_heights_fallback(self) -> None:
        """Verify fallback to (texture_width * scale_x, texture_height * scale_y) on invalid heights."""
        assert calculate_parallax_layer_size(
            texture_width=100.0,
            texture_height=0.0,
            target_height=400.0,
            scale_x=2.0,
            scale_y=3.0,
        ) == (pytest.approx(200.0), pytest.approx(0.0))

        assert calculate_parallax_layer_size(
            texture_width=100.0,
            texture_height=50.0,
            target_height=0.0,
            scale_x=2.0,
            scale_y=3.0,
        ) == (pytest.approx(200.0), pytest.approx(150.0))
