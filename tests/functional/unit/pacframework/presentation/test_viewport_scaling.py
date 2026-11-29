"""Tests for ViewportManager and letterbox coordinate transformations."""

import pytest

from pacframework.presentation.viewport import ViewportManager, ViewportRect


class TestViewportManager:
    """Test suite for ViewportManager pure mathematical calculations and transformations."""

    @pytest.mark.feature("F-FW-VIEWPORT-CAMERA-001", hash="e5526")
    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-001-C-001", hash="59707")
    def test_compute_letterbox_exact_match(self) -> None:
        """Window matching virtual resolution (1280x720) exactly."""
        vp = ViewportManager.compute_letterbox_viewport(
            window_width=1280,
            window_height=720,
            virtual_width=1280,
            virtual_height=720,
        )
        assert vp.x == 0
        assert vp.y == 0
        assert vp.width == 1280
        assert vp.height == 720
        assert vp.scale == pytest.approx(1.0)

    def test_compute_letterbox_4k_upscale_16_9(self) -> None:
        """Window upscaled uniformly to 4K UHD (3840x2160, 16:9)."""
        vp = ViewportManager.compute_letterbox_viewport(
            window_width=3840,
            window_height=2160,
            virtual_width=1280,
            virtual_height=720,
        )
        assert vp.x == 0
        assert vp.y == 0
        assert vp.width == 3840
        assert vp.height == 2160
        assert vp.scale == pytest.approx(3.0)

    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-001-C-002", hash="6caa2")
    def test_compute_pillarbox_ultrawide_21_9(self) -> None:
        """Window in 21:9 aspect ratio (2560x1080) producing pillarboxes on left/right."""
        vp = ViewportManager.compute_letterbox_viewport(
            window_width=2560,
            window_height=1080,
            virtual_width=1280,
            virtual_height=720,
        )
        # Height limits scale: 1080 / 720 = 1.5. Width should be 1280 * 1.5 = 1920.
        assert vp.scale == pytest.approx(1.5)
        assert vp.width == 1920
        assert vp.height == 1080
        assert vp.y == 0
        assert vp.x == (2560 - 1920) // 2  # 320px left margin

    def test_compute_letterbox_narrow_4_3(self) -> None:
        """Window in 4:3 aspect ratio (1024x768) producing letterboxes on top/bottom."""
        vp = ViewportManager.compute_letterbox_viewport(
            window_width=1024,
            window_height=768,
            virtual_width=1280,
            virtual_height=720,
        )
        # Width limits scale: 1024 / 1280 = 0.8. Height should be 720 * 0.8 = 576.
        assert vp.scale == pytest.approx(0.8)
        assert vp.width == 1024
        assert vp.height == 576
        assert vp.x == 0
        assert vp.y == (768 - 576) // 2  # 96px top/bottom margin

    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-001-C-003", hash="f5c6a")
    def test_compute_letterbox_invalid_zero_dimensions(self) -> None:
        """Safe fallback on zero or negative dimensions."""
        vp = ViewportManager.compute_letterbox_viewport(
            window_width=0, window_height=0, virtual_width=1280, virtual_height=720
        )
        assert vp.width == 0
        assert vp.height == 0
        assert vp.scale == 1.0

    @pytest.mark.feature("F-FW-VIEWPORT-CAMERA-002", hash="90961")
    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-002-C-001", hash="2b825")
    def test_screen_to_virtual_unprojection_exact(self) -> None:
        """Screen coordinate unprojection with 1:1 scale."""
        vp = ViewportRect(x=0, y=0, width=1280, height=720, scale=1.0)
        vx, vy = ViewportManager.screen_to_virtual(
            screen_pos=(640.0, 360.0), viewport=vp, virtual_width=1280, virtual_height=720
        )
        assert vx == pytest.approx(640.0)
        assert vy == pytest.approx(360.0)

    def test_screen_to_virtual_unprojection_ultrawide_pillarbox(self) -> None:
        """Screen coordinate unprojection inside and outside pillarbox area."""
        vp = ViewportRect(x=320, y=0, width=1920, height=1080, scale=1.5)

        # Center of game screen (x = 320 + 960 = 1280, y = 540)
        vx, vy = ViewportManager.screen_to_virtual(
            screen_pos=(1280.0, 540.0), viewport=vp, virtual_width=1280, virtual_height=720
        )
        assert vx == pytest.approx(640.0)
        assert vy == pytest.approx(360.0)

        # Click inside left black bar (x = 100) -> clamped to 0.0
        vx_clamped, vy_clamped = ViewportManager.screen_to_virtual(
            screen_pos=(100.0, 540.0), viewport=vp, virtual_width=1280, virtual_height=720, clamp=True
        )
        assert vx_clamped == 0.0
        assert vy_clamped == pytest.approx(360.0)

        # Click inside left black bar unclamped -> negative virtual x
        vx_unclamped, _ = ViewportManager.screen_to_virtual(
            screen_pos=(100.0, 540.0), viewport=vp, virtual_width=1280, virtual_height=720, clamp=False
        )
        assert vx_unclamped == pytest.approx((100.0 - 320.0) / 1.5)

    @pytest.mark.constraint("F-FW-VIEWPORT-CAMERA-002-C-002", hash="bc29d")
    def test_virtual_to_screen_projection(self) -> None:
        """Virtual coordinate to screen projection."""
        vp = ViewportRect(x=320, y=0, width=1920, height=1080, scale=1.5)
        sx, sy = ViewportManager.virtual_to_screen(virtual_pos=(640.0, 360.0), viewport=vp)
        assert sx == pytest.approx(1280.0)
        assert sy == pytest.approx(540.0)
