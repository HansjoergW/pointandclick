"""Unit tests for ViewportManager coordinate transformations and letterboxing."""

from pacframework.presentation.viewport import ViewportManager, ViewportRect


def test_compute_letterbox_viewport() -> None:
    """Verifies aspect ratio preservation and centering in window coordinates."""
    # 16:9 window exactly matching 16:9 virtual
    vp1 = ViewportManager.compute_letterbox_viewport(
        window_width=1280, window_height=720, virtual_width=1280, virtual_height=720
    )
    assert vp1.x == 0
    assert vp1.y == 0
    assert vp1.width == 1280
    assert vp1.height == 720
    assert vp1.scale == 1.0

    # Wider window (pillarbox: black bars left and right)
    vp2 = ViewportManager.compute_letterbox_viewport(
        window_width=1920, window_height=720, virtual_width=1280, virtual_height=720
    )
    assert vp2.x == (1920 - 1280) // 2
    assert vp2.y == 0
    assert vp2.width == 1280
    assert vp2.scale == 1.0


def test_coordinate_transforms_roundtrip() -> None:
    """Verifies screen to virtual and virtual to screen bi-directional conversion."""
    vp = ViewportRect(x=100, y=50, width=1280, height=720, scale=1.0)

    # Virtual (300, 200) -> Screen (400, 250)
    screen = ViewportManager.virtual_to_screen(virtual_pos=(300.0, 200.0), viewport=vp)
    assert screen == (400.0, 250.0)

    # Screen (400, 250) -> Virtual (300, 200)
    virtual = ViewportManager.screen_to_virtual(screen_pos=(400.0, 250.0), viewport=vp)
    assert virtual == (300.0, 200.0)


def test_screen_to_virtual_clamping() -> None:
    """Verifies coordinate clamping outside virtual design canvas."""
    vp = ViewportRect(x=100, y=50, width=1280, height=720, scale=1.0)

    # Way out left and below
    virt = ViewportManager.screen_to_virtual(screen_pos=(0.0, 0.0), viewport=vp, clamp=True)
    assert virt == (0.0, 0.0)

    # Beyond top-right
    virt_max = ViewportManager.screen_to_virtual(screen_pos=(5000.0, 5000.0), viewport=vp, clamp=True)
    assert virt_max == (1280.0, 720.0)
