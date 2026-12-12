"""End-to-End test for UC-FW-005: Virtual Viewport Letterboxing, Window Resize & 2D Camera Controls."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-005")
def test_viewport_letterboxing_and_camera(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-005: Letterboxing/pillarboxing, timed zoom interpolation, void-free clamping, zoomed clicks, GUI lock."""
    driver = gameplay_driver

    driver.step("Step 1: Resize window to 640x480 (4:3) and verify vertical letterboxing")
    driver.resize_window(width=640, height=480)
    vp_4_3 = driver.get_viewport_rect()
    assert vp_4_3.y > 0
    assert vp_4_3.x == 0
    assert abs((vp_4_3.width / vp_4_3.height) - (16.0 / 9.0)) < 0.02

    driver.step("Step 2: Resize window to 960x360 (ultrawide) and verify horizontal pillarboxing")
    driver.resize_window(width=960, height=360)
    vp_wide = driver.get_viewport_rect()
    assert vp_wide.x > 0
    assert vp_wide.y == 0
    assert abs((vp_wide.width / vp_wide.height) - (16.0 / 9.0)) < 0.02

    driver.step("Step 3: Request timed camera zoom (1.5 over 0.5s) and verify intermediate interpolation")
    driver.request_camera_zoom(zoom=1.5, duration=0.5)
    driver.advance_frames(count=15, dt=1.0 / 60.0)
    mid_zoom = driver.get_camera_zoom()
    assert 1.05 < mid_zoom < 1.48

    driver.advance_until(predicate=lambda d: abs(d.get_camera_zoom() - 1.5) <= 0.02, timeout_s=3.0)
    assert driver.get_camera_zoom() == pytest.approx(1.5, abs=0.02)

    driver.step("Step 4: Verify strict void-free camera clamping [213.33, 426.67] x [120.0, 240.0] at zoom 1.5")
    cam_pos = driver.get_camera_position()
    assert 213.30 <= cam_pos.x <= 426.70
    assert 119.95 <= cam_pos.y <= 240.05

    driver.step("Step 5: Verify GUI camera remains screen-locked at zoom 1.0 and center (320, 180)")
    gui_pos, gui_zoom = driver.get_gui_camera_state()
    assert gui_zoom == pytest.approx(1.0, abs=0.01)
    assert gui_pos.x == pytest.approx(320.0, abs=1.0)
    assert gui_pos.y == pytest.approx(180.0, abs=1.0)

    driver.step("Step 6: Perform real click unprojection at zoom == 1.5 and verify player arrival at (300, 55)")
    driver.click_world(x=300.0, y=55.0)
    assert driver.is_player_moving is True
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=6.0)
    assert abs(driver.player_position.x - 300.0) <= 5.0
    assert abs(driver.player_position.y - 55.0) <= 5.0

    driver.step("Step 7: Request camera reset and verify zoom returns to 1.0")
    driver.request_camera_reset(duration=0.2)
    driver.advance_until(predicate=lambda d: abs(d.get_camera_zoom() - 1.0) <= 0.02, timeout_s=3.0)
    assert driver.get_camera_zoom() == pytest.approx(1.0, abs=0.02)
