"""End-to-End test for UC-FW-005: Virtual Viewport Letterboxing, Window Resize & 2D Camera Controls."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-005")
def test_viewport_letterboxing_and_camera(gameplay_driver: GameplayAppDriver) -> None:
    """UC-FW-005: Player resizes window to 4:3 and ultrawide, clicks through letterbox, and controls 2D camera.

    Steps:
    1. Resize window to 640x480 (4:3) and verify vertical letterboxing preserving 16:9.
    2. Click virtual world coordinate (300, 55) through letterboxed viewport and verify arrival.
    3. Resize window to 960x360 (ultrawide) and verify horizontal pillarboxing preserving 16:9.
    4. Request camera zoom to 1.5 and verify zoom and scene-boundary clamping.
    5. Request camera reset and verify zoom returns to 1.0.
    """
    driver = gameplay_driver

    driver.step("Step 1: Resize window to 640x480 (4:3) and verify vertical letterboxing")
    driver.resize_window(width=640, height=480)
    vp_4_3 = driver.get_viewport_rect()
    assert vp_4_3.y > 0
    assert vp_4_3.x == 0
    assert abs((vp_4_3.width / vp_4_3.height) - (16.0 / 9.0)) < 0.02

    driver.step("Step 2: Click (300, 55) through letterboxed viewport and wait for arrival")
    driver.click_world(x=300.0, y=55.0)
    assert driver.is_player_moving is True
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=5.0)
    assert abs(driver.player_position.x - 300.0) <= 5.0
    assert abs(driver.player_position.y - 55.0) <= 5.0

    driver.step("Step 3: Resize window to 960x360 (ultrawide) and verify horizontal pillarboxing")
    driver.resize_window(width=960, height=360)
    vp_wide = driver.get_viewport_rect()
    assert vp_wide.x > 0
    assert vp_wide.y == 0
    assert abs((vp_wide.width / vp_wide.height) - (16.0 / 9.0)) < 0.02

    driver.step("Step 4: Request camera zoom 1.5 and verify zoom & scene-boundary clamping")
    driver.request_camera_zoom(zoom=1.5)
    driver.advance_until(predicate=lambda d: abs(d.get_camera_zoom() - 1.5) <= 0.05, timeout_s=3.0)
    assert abs(driver.get_camera_zoom() - 1.5) <= 0.05
    cam_pos = driver.get_camera_position()
    assert 0.0 <= cam_pos.x <= 640.0
    assert 0.0 <= cam_pos.y <= 360.0

    driver.step("Step 5: Request camera reset and verify zoom returns to 1.0")
    driver.request_camera_reset()
    driver.advance_until(predicate=lambda d: abs(d.get_camera_zoom() - 1.0) <= 0.05, timeout_s=3.0)
    assert abs(driver.get_camera_zoom() - 1.0) <= 0.05
