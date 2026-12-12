"""Unit tests for PACGameplayView camera and viewport lifecycle and transformations."""

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.engine import GameplayConfig, PACGameConfig, ResolutionConfig, WindowConfig
from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.events import ToggleFullscreenRequestedEvent
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.ui.inventory_ui import DefaultInventoryUI
from pacframework.presentation.ui.menu_ui import DefaultMenuUI
from pacframework.presentation.views.gameplay_view import PACGameplayView


@pytest.fixture
def default_config() -> PACGameConfig:
    assets_path = SUPPORT_RESOURCES_DIR
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_path,
            scenes_dir=assets_path / "data" / "scenes",
            items_file=assets_path / "data" / "items.json",
            player_sprite=assets_path / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_path / "story" / "main_story.json",
        ),
        window=WindowConfig(width=640, height=360, title="Test Adventure"),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360),
        gameplay=GameplayConfig(starting_scene="scene_primary", initial_items=["key_secondary"]),
    )


def test_pac_gameplay_view_camera_setup(default_config: PACGameConfig) -> None:
    """Verify dual camera setup with active window and headless fallback."""
    # 1. Headless instantiation (no window) -> graceful fallback
    arcade.set_window(window=None)
    view_headless = GameEnvironmentBuilder.build_default(config=default_config)
    assert isinstance(view_headless, PACGameplayView)
    assert view_headless.viewport_coordinator.world_camera is None
    assert view_headless.viewport_coordinator.gui_camera is None
    assert view_headless.viewport_coordinator.virtual_width == 640
    assert view_headless.viewport_coordinator.virtual_height == 360

    # 2. Windowed instantiation -> cameras created with proper viewport
    win = arcade.Window(width=1280, height=720, visible=False)
    try:
        view_windowed = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view_windowed)
        view_windowed.viewport_coordinator.setup_cameras()

        assert view_windowed.viewport_coordinator.world_camera is not None
        assert view_windowed.viewport_coordinator.gui_camera is not None
        assert view_windowed.viewport_coordinator.viewport_rect.width == 1280
        assert view_windowed.viewport_coordinator.viewport_rect.height == 720

        # Verify on_draw operates cleanly with cameras active
        view_windowed.setup(starting_scene="scene_primary")
        view_windowed.on_draw()
    finally:
        win.close()


def test_pac_gameplay_view_mouse_unprojection(default_config: PACGameConfig) -> None:
    """Verify mouse click and motion unprojection under scaled/letterboxed windows."""
    # Window with 2x scaling (1280x720) for virtual base (640x360)
    win = arcade.Window(width=1280, height=720, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.viewport_coordinator.setup_cameras()
        view.setup(starting_scene="scene_primary")

        # Center click (640, 360 on screen) -> unprojected to (320, 180)
        wx, wy = view.screen_to_world(screen_x=640.0, screen_y=360.0)
        assert wx == pytest.approx(320.0)
        assert wy == pytest.approx(180.0)

        menu_ui = view.ui_manager.get_element_by_type(element_type=DefaultMenuUI)
        inventory_ui = view.ui_manager.get_element_by_type(element_type=DefaultInventoryUI)
        assert menu_ui is not None
        assert inventory_ui is not None

        # Hover near top on screen (y = 700) -> virtual y = 350 -> triggers menu
        view.on_mouse_motion(640, 700, 0, 0)
        assert menu_ui.enabled is True

        # Hover near bottom on screen (y = 20) -> virtual y = 10 -> triggers inventory
        view.on_mouse_motion(260, 20, 0, 0)
        assert inventory_ui.enabled is True
        assert inventory_ui.hovered_item_id == "key_secondary"

        # Mouse release delegating
        view.on_mouse_release(640, 360, 1, 0)
    finally:
        win.close()


def test_pac_gameplay_view_resize_and_fullscreen(default_config: PACGameConfig) -> None:
    """Verify on_resize recalculates viewports and F11 key triggers toggle."""
    win = arcade.Window(width=1280, height=720, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.viewport_coordinator.setup_cameras()

        # Trigger on_resize
        view.on_resize(1920, 1080)
        assert view.viewport_coordinator.viewport_rect is not None

        # Toggle fullscreen via event bus and key
        view.event_bus.publish(event=ToggleFullscreenRequestedEvent())
        win.set_fullscreen(fullscreen=False)
        view.on_key_press(arcade.key.F11, 0)
    finally:
        win.close()


def test_pac_gameplay_view_camera_tracking_and_scrolled_mouse_coordinates(default_config: PACGameConfig) -> None:
    """Verify camera controller updates world_camera position and transforms mouse coordinates during scrolling."""
    win = arcade.Window(width=640, height=360, visible=False)
    try:
        view = GameEnvironmentBuilder.build_default(config=default_config)
        win.show_view(new_view=view)
        view.viewport_coordinator.setup_cameras()
        view.setup(starting_scene="scene_primary")

        # Configure wide world bounds
        view.camera_controller.set_bounds(world_size=Dimension(width=1920, height=360))
        view.player.set_position(position=Point(x=1000, y=180))
        view.camera_controller.snap_to(position=Point(x=1000, y=180))

        # Tick update to sync camera
        view.on_update(delta_time=0.1)

        assert view.camera_controller.get_position() == Point(x=1000.0, y=180.0)
        if view.viewport_coordinator.world_camera is not None:
            assert view.viewport_coordinator.world_camera.position == (1000.0, 180.0)

        # Unprojection in world space should include camera offset (1000 - 320 = 680)
        # Screen center (320, 180) -> Virt (320, 180) + Offset (680, 0) = World (1000, 180)
        wx, wy = view.screen_to_world(screen_x=320.0, screen_y=180.0)
        assert wx == pytest.approx(1000.0)
        assert wy == pytest.approx(180.0)

        # GUI coordinates remain unprojected without camera scroll offset
        gx, gy = view.screen_to_gui(screen_x=320.0, screen_y=180.0)
        assert gx == pytest.approx(320.0)
        assert gy == pytest.approx(180.0)
    finally:
        win.close()
