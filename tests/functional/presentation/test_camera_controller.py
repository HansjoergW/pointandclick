from pacframework.presentation.camera_controller import CameraController


class DummyEntity:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y


def test_camera_controller_initial_position():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
        lerp_speed=5.0,
        pixel_snap=True,
    )
    # Default initial center is at (vw/2, vh/2)
    assert cam.get_position() == (640.0, 360.0)
    assert cam.get_view_offset() == (0.0, 0.0)


def test_camera_controller_snap_to_within_bounds():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
    )
    cam.snap_to(1500.0, 360.0)
    assert cam.get_position() == (1500.0, 360.0)
    assert cam.get_view_offset() == (860.0, 0.0)


def test_camera_controller_clamping_left_and_right():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
    )
    # Trying to snap beyond left boundary (e.g. x = 200, min allowed center is 640)
    cam.snap_to(200.0, 360.0)
    assert cam.get_position() == (640.0, 360.0)

    # Trying to snap beyond right boundary (3840 - 640 = 3200)
    cam.snap_to(3500.0, 360.0)
    assert cam.get_position() == (3200.0, 360.0)


def test_camera_controller_world_smaller_than_viewport():
    # When world dimension is smaller or equal to viewport, camera center locks to world_dim / 2
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=800,
        world_height=600,
    )
    cam.snap_to(1000.0, 1000.0)
    assert cam.get_position() == (400.0, 300.0)


def test_camera_controller_entity_tracking_with_lerp():
    player = DummyEntity(x=640.0, y=360.0)
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
        lerp_speed=5.0,
        pixel_snap=False,
    )
    cam.set_target(player)
    cam.snap_to(640.0, 360.0)

    # Move player to x = 1640
    player.x = 1640.0
    cam.update(0.1)

    pos_x, pos_y = cam.get_position()
    assert 640.0 < pos_x < 1640.0
    assert pos_y == 360.0


def test_camera_controller_static_target_tuple():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
        lerp_speed=10.0,
    )
    cam.set_target((2000.0, 360.0))
    # Update with large dt to approach target closely
    cam.update(1.0)
    assert cam.get_position()[0] == 2000.0


def test_camera_controller_deadzone():
    player = DummyEntity(x=640.0, y=360.0)
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
        deadzone_width=100.0,
        deadzone_height=100.0,
        lerp_speed=5.0,
    )
    cam.set_target(player)
    cam.snap_to(640.0, 360.0)

    # Small movement within deadzone (<= 50px delta from center)
    player.x = 680.0
    cam.update(0.1)
    # Position should not change because player is inside deadzone
    assert cam.get_position() == (640.0, 360.0)

    # Move outside deadzone
    player.x = 750.0  # target_center = 750 - 50 = 700
    cam.update(0.1)
    assert cam.get_position()[0] > 640.0


def test_camera_controller_set_bounds():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=1280,
        world_height=720,
    )
    assert cam.get_position() == (640.0, 360.0)
    cam.set_bounds(2560.0, 720.0)
    cam.snap_to(2000.0, 360.0)
    assert cam.get_position() == (1920.0, 360.0)  # max allowed center is 2560 - 640 = 1920


def test_camera_controller_deadzone_vertical_and_clamping_coverage():
    player = DummyEntity(x=640.0, y=360.0)
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=1440,
        deadzone_width=100.0,
        deadzone_height=100.0,
        lerp_speed=5.0,
    )
    cam.set_target(player)
    cam.snap_to(640.0, 360.0)

    # Vertical deadzone checks
    player.y = 380.0
    cam.update(0.1)
    assert cam.get_position()[1] == 360.0

    player.y = 500.0
    cam.update(0.1)
    assert cam.get_position()[1] > 360.0

    # Negative deadzone movement
    player.x = 400.0
    player.y = 200.0
    cam.update(0.1)

    # Test update with no target or non-positive dt
    cam.set_target(None)
    cam.update(0.1)
    cam.set_target(player)
    cam.update(0.0)

    # Target without x, y attributes
    cam.set_target("invalid_target")
    cam.update(0.1)


def test_camera_controller_zoom_methods():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
    )
    assert cam.get_zoom() == 1.0

    # Test set_zoom (immediate)
    cam.set_zoom(1.5)
    assert cam.get_zoom() == 1.5

    # Test zoom_to with duration
    cam.zoom_to(2.0, duration=1.0)
    cam.update(0.5)
    assert 1.5 < cam.get_zoom() < 2.0
    cam.update(0.6)
    assert cam.get_zoom() == 2.0

    # Test reset_zoom
    cam.reset_zoom(duration=0.5)
    cam.update(0.6)
    assert cam.get_zoom() == 1.0

    # Test exponential zoom without duration
    cam.zoom_to(1.8, duration=0.0, speed=10.0)
    cam.update(1.0)
    assert round(cam.get_zoom(), 2) == 1.8


def test_camera_controller_zoom_aware_clamping():
    cam = CameraController(
        viewport_width=1280,
        viewport_height=720,
        world_width=3840,
        world_height=720,
    )
    # At zoom = 2.0, visible width is 1280 / 2.0 = 640. Min center X becomes 320 instead of 640
    cam.set_zoom(2.0)
    cam.snap_to(320.0, 360.0)
    assert cam.get_position() == (320.0, 360.0)

    # Snap beyond zoom-adjusted min allowed (e.g. 100) -> clamped to 320
    cam.snap_to(100.0, 360.0)
    assert cam.get_position() == (320.0, 360.0)
