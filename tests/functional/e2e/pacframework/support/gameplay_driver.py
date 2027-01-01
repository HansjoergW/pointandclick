"""Player-perspective Page Object Driver facade for pacframework E2E tests."""

from __future__ import annotations

import time
from collections.abc import Callable

import arcade
from tests.functional.e2e.pacframework.support.platform_driver import PlatformAppDriver
from tests.functional.e2e.pacframework.support.ui_driver import UiAppDriver

from pacframework.builder.context_builder import GameContextBuilder
from pacframework.builder.environment_builder import GameEnvironmentBuilder
from pacframework.core.audio.audio_manager import AudioManager
from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events import CameraResetRequestedEvent, CameraZoomRequestedEvent
from pacframework.core.navigation.direction import Direction
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.scene_manager import evaluate_condition
from pacframework.presentation.ui.dialog_ui import DefaultDialogUI
from pacframework.presentation.viewport import ViewportManager, ViewportRect
from pacframework.presentation.views.gameplay_view import PACGameplayView


class GameplayAppDriver:
    """User-intent driver facade wrapping PACGameplayView and an Arcade window.

    All Player E2E tests under ``tests/functional/e2e/pacframework/`` interact
    exclusively through this facade so tests remain decoupled from Arcade
    window lifecycles and internal view sections.
    """

    def __init__(
        self,
        *,
        config: PACGameConfig,
        headed: bool = False,
        slowmo_ms: int = 0,
    ) -> None:
        """Boot PACGameplayView inside a headless or visible Arcade window.

        Args:
            config: Synthetic game configuration profile.
            headed: If True, open a visible desktop window for visual inspection.
            slowmo_ms: Optional pacing delay in milliseconds between announced steps.
        """
        self._config = config
        self._headed = headed
        self._slowmo_ms = slowmo_ms
        self._window: arcade.Window | None = arcade.Window(
            width=config.window.width,
            height=config.window.height,
            title="PACFramework E2E",
            visible=headed,
        )
        headless_driver = HeadlessAudioDriver()
        headless_audio = AudioManager(
            driver=headless_driver,
            master_volume=config.audio.master_volume,
            music_volume=config.audio.music_volume,
            ambience_volume=config.audio.ambience_volume,
            sfx_volume=config.audio.sfx_volume,
            ui_volume=config.audio.ui_volume,
            voice_volume=config.audio.voice_volume,
            muted=config.audio.mute,
        )
        context = GameContextBuilder.build_context(config=config, audio=headless_audio)
        self._view: PACGameplayView = GameEnvironmentBuilder.build_default(config=config, context=context)
        self._window.show_view(new_view=self._view)
        self._view.setup(starting_scene=config.gameplay.starting_scene)
        self._view.on_resize(width=config.window.width, height=config.window.height)
        self.ui = UiAppDriver(view=self._view, render_callback=self._render_if_headed)
        self.platform = PlatformAppDriver(
            view=self._view,
            audio_driver=headless_driver,
            render_callback=self._render_if_headed,
        )
        self._render_if_headed()

    def close(self) -> None:
        """Close the Arcade window cleanly to prevent OpenGL context leaks."""
        if self._window is not None:
            self._window.close()
            self._window = None

    def render_frame(self) -> None:
        """Execute a full PACGameplayView.on_draw() pass on the active Arcade window."""
        if self._window is None:
            raise RuntimeError("Cannot render frame after GameplayAppDriver.close().")
        self._window.switch_to()
        self._window.clear()
        self._view.on_draw()
        if self._headed:
            self._window.flip()

    def set_story_variable(self, *, var_name: str, value: object) -> None:
        """Set a declared Ink story variable on the active narrative runner."""
        if self._view.context.ink_runner is not None:
            self._view.context.ink_runner.set_variable(var_name=var_name, value=value)

    def get_parallax_layer_scale(self, *, layer_id: str) -> tuple[float, float, bool]:
        """Return (scale_x, scale_y, repeat_y) for a parallax layer in the active scene."""
        scene = self._view.context.scene_manager.current_scene
        assert scene is not None
        layer = next(ly for ly in scene.scenery.layers if ly.id == layer_id)
        return (layer.scale_x, layer.scale_y, layer.repeat_y)

    def step(self, description: str) -> None:
        """Announce an E2E scenario step and apply optional slowmo pacing."""
        if self._slowmo_ms > 0:
            print(f"  [FW-E2E] {description}", flush=True)
            time.sleep(self._slowmo_ms / 1000.0)

    def world_to_screen(self, *, x: float, y: float) -> tuple[float, float]:
        """Convert virtual world coordinates to physical window coordinates.

        Args:
            x: Virtual world X coordinate.
            y: Virtual world Y coordinate.

        Returns:
            Physical ``(screen_x, screen_y)`` window coordinates.
        """
        coord = self._view.viewport_coordinator
        cam_pos = coord.camera_controller.get_position()
        zoom = max(0.1, coord.camera_controller.get_zoom())
        virt_x = (x - cam_pos.x) * zoom + (coord.virtual_width / 2.0)
        virt_y = (y - cam_pos.y) * zoom + (coord.virtual_height / 2.0)
        return ViewportManager.virtual_to_screen(
            virtual_pos=(virt_x, virt_y),
            viewport=coord.viewport_rect,
        )

    def click_world(self, *, x: float, y: float, button: int = arcade.MOUSE_BUTTON_LEFT) -> None:
        """Click a virtual world coordinate via PACGameplayView's full viewport/UI pipeline.

        Args:
            x: Virtual world X coordinate.
            y: Virtual world Y coordinate.
            button: Arcade mouse button constant (default left click).
        """
        screen_x, screen_y = self.world_to_screen(x=x, y=y)
        self._view.on_mouse_press(screen_x, screen_y, button, 0)
        self._view.on_mouse_release(screen_x, screen_y, button, 0)
        self._render_if_headed()

    def click_hotspot(self, *, hotspot_id: str, button: int = arcade.MOUSE_BUTTON_LEFT) -> None:
        """Locate a hotspot in the active scene and click its world-space center.

        Args:
            hotspot_id: Identifier of the hotspot to click.
            button: Arcade mouse button constant (default left click).
        """
        scene = self._view.scene_manager.current_scene
        assert scene is not None, "No active scene loaded"
        hotspot = next((hs for hs in scene.hotspots if hs.id == hotspot_id), None)
        assert hotspot is not None, f"Hotspot '{hotspot_id}' not found in scene '{scene.id}'"

        entity_lookup_id = hotspot.target_entity_id if hotspot.target_entity_id is not None else hotspot_id
        entity = self._view.scene_manager.get_entity(entity_id=entity_lookup_id)
        if hotspot.polygon is not None and hotspot.polygon.vertices:
            verts = hotspot.polygon.vertices
            cx = sum(p.x for p in verts) / len(verts) + (entity.x if entity is not None else 0.0)
            cy = sum(p.y for p in verts) / len(verts) + (entity.y if entity is not None else 0.0)
        elif entity is not None:
            min_x, min_y, max_x, max_y = entity.get_relative_bounding_box()
            cx = entity.x + (min_x + max_x) / 2.0
            cy = entity.y + (min_y + max_y) / 2.0
        else:
            msg = f"Hotspot '{hotspot_id}' has neither polygon vertices nor a bound entity"
            raise AssertionError(msg)

        self.click_world(x=cx, y=cy, button=button)

    def right_click_world(self, *, x: float, y: float) -> None:
        """Right-click a virtual world coordinate via PACGameplayView's input pipeline."""
        self.click_world(x=x, y=y, button=arcade.MOUSE_BUTTON_RIGHT)

    def right_click_hotspot(self, *, hotspot_id: str) -> None:
        """Right-click the world-space center of a named hotspot."""
        self.click_hotspot(hotspot_id=hotspot_id, button=arcade.MOUSE_BUTTON_RIGHT)

    def hover_world(self, *, x: float, y: float) -> None:
        """Move the pointer to a virtual world coordinate through PACGameplayView.on_mouse_motion."""
        screen_x, screen_y = self.world_to_screen(x=x, y=y)
        self._view.on_mouse_motion(screen_x, screen_y, 1.0, 1.0)
        self._render_if_headed()

    def hover_hotspot(self, *, hotspot_id: str) -> None:
        """Move the pointer to the world-space center of a named hotspot."""
        scene = self._view.scene_manager.current_scene
        assert scene is not None, "No active scene loaded"
        hotspot = next((hs for hs in scene.hotspots if hs.id == hotspot_id), None)
        assert hotspot is not None, f"Hotspot '{hotspot_id}' not found in scene '{scene.id}'"
        assert hotspot.polygon is not None
        assert hotspot.polygon.vertices
        verts = hotspot.polygon.vertices
        cx = sum(p.x for p in verts) / len(verts)
        cy = sum(p.y for p in verts) / len(verts)
        self.hover_world(x=cx, y=cy)

    def leave_window(self) -> None:
        """Simulate the pointer leaving the gameplay window."""
        self._view.on_mouse_leave(0.0, 0.0)
        self._render_if_headed()

    @property
    def cursor_state(self) -> str:
        """Return the active DefaultCursorUI logical cursor state."""
        from pacframework.presentation.ui.cursor_ui import DefaultCursorUI

        cursor_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultCursorUI)
        assert cursor_ui is not None, "DefaultCursorUI not registered"
        return cursor_ui.cursor_state

    @property
    def cursor_tooltip_lines(self) -> list[str]:
        """Return the formatted hover tooltip lines currently active on DefaultCursorUI."""
        from pacframework.presentation.ui.cursor_ui import DefaultCursorUI

        cursor_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultCursorUI)
        if cursor_ui is None or cursor_ui.hover_context is None:
            return []
        return cursor_ui.format_tooltip_lines(hover=cursor_ui.hover_context)

    @property
    def is_cursor_in_window(self) -> bool:
        """Return whether DefaultCursorUI considers the pointer inside the window."""
        from pacframework.presentation.ui.cursor_ui import DefaultCursorUI

        cursor_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultCursorUI)
        return cursor_ui is not None and cursor_ui.is_pointer_in_window

    def advance_frames(self, *, count: int, dt: float = 1.0 / 60.0) -> None:
        """Step the gameplay simulation forward deterministically by ``count`` frames.

        Args:
            count: Number of fixed-timestep updates to execute.
            dt: Simulated delta time per frame in seconds.
        """
        for _ in range(count):
            self._view.on_update(delta_time=dt)
            self._render_if_headed()

    def advance_until(
        self,
        *,
        predicate: Callable[[GameplayAppDriver], bool],
        timeout_s: float = 5.0,
        dt: float = 1.0 / 60.0,
    ) -> None:
        """Step simulation deterministically until ``predicate(self)`` becomes True.

        Args:
            predicate: Condition evaluated after each simulated frame.
            timeout_s: Maximum simulated time in seconds before failing.
            dt: Simulated delta time per frame in seconds.
        """
        elapsed = 0.0
        while elapsed <= timeout_s:
            if predicate(self):
                return
            self._view.on_update(delta_time=dt)
            self._render_if_headed()
            elapsed += dt
        msg = f"Condition not satisfied within {timeout_s:.2f}s of simulated time."
        raise AssertionError(msg)

    @property
    def current_scene_id(self) -> str:
        """Return the active scene ID."""
        scene = self._view.scene_manager.current_scene
        assert scene is not None, "No active scene loaded"
        return scene.id

    @property
    def player_position(self) -> Point:
        """Return the player's current world-space position."""
        return Point(x=self._view.player.x, y=self._view.player.y)

    @property
    def is_player_moving(self) -> bool:
        """Return True while the player character is traversing a path."""
        return bool(self._view.player.is_moving)

    @property
    def is_dialog_active(self) -> bool:
        """Return True when DefaultDialogUI is currently displaying modal dialogue."""
        dialog_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
        return dialog_ui is not None and bool(dialog_ui.active)

    @property
    def active_dialog_text(self) -> str:
        """Return the text currently shown in DefaultDialogUI (empty if inactive)."""
        dialog_ui = self._view.ui_manager.get_element_by_type(element_type=DefaultDialogUI)
        if dialog_ui is None or not dialog_ui.active:
            return ""
        return str(dialog_ui.text)

    @property
    def inventory_items(self) -> list[str]:
        """Return the list of item IDs currently held in the player's inventory."""
        return list(self._view.context.inventory.items)

    def resize_window(self, *, width: int, height: int) -> None:
        """Resize the Arcade window and trigger PACGameplayView viewport recalculation.

        Args:
            width: New physical window width in pixels.
            height: New physical window height in pixels.
        """
        if self._window is not None:
            self._window.set_size(width, height)
        self._view.on_resize(width=width, height=height)
        self._render_if_headed()

    def get_viewport_rect(self) -> ViewportRect:
        """Return the active letterboxed/pillarboxed ViewportRect."""
        return self._view.viewport_coordinator.viewport_rect

    def get_camera_position(self) -> Point:
        """Return the current 2D camera center in world coordinates."""
        return self._view.viewport_coordinator.camera_controller.get_position()

    def get_camera_zoom(self) -> float:
        """Return the current 2D camera zoom factor."""
        return float(self._view.viewport_coordinator.camera_controller.get_zoom())

    def request_camera_zoom(self, *, zoom: float, duration: float = 0.0) -> None:
        """Publish CameraZoomRequestedEvent to zoom the camera smoothly or immediately.

        Args:
            zoom: Target camera zoom factor.
            duration: Transition duration in seconds (default 0.0 for immediate snap).
        """
        self._view.context.event_bus.publish(
            event=CameraZoomRequestedEvent(target_zoom=zoom, duration=duration),
        )
        self.advance_frames(count=1)

    def request_camera_reset(self, *, duration: float = 0.0) -> None:
        """Publish CameraResetRequestedEvent to restore default camera zoom and tracking.

        Args:
            duration: Transition duration in seconds (default 0.0 for immediate snap).
        """
        self._view.context.event_bus.publish(
            event=CameraResetRequestedEvent(duration=duration),
        )
        self.advance_frames(count=1)

    def get_entity_position(self, *, entity_id: str) -> Point:
        """Return the current world-space position of a named entity in the active scene.

        Args:
            entity_id: Unique entity identifier.

        Returns:
            Entity position as ``Point(x, y)``.
        """
        entity = self._view.scene_manager.get_entity(entity_id=entity_id)
        assert entity is not None, f"Entity '{entity_id}' not found in active scene"
        return Point(x=entity.x, y=entity.y)

    def get_player_scale(self) -> float:
        """Return the player entity's current perspective-interpolated scale."""
        return float(self._view.player.current_scale)

    def get_entity_scale(self, *, entity_id: str) -> float:
        """Return a named moving entity's current perspective-interpolated scale.

        Args:
            entity_id: Unique entity identifier registered in the active scene.

        Returns:
            Entity current scale factor.
        """
        from pacframework.core.scene.entities import MovingEntity

        entity = self._view.scene_manager.get_entity(entity_id=entity_id)
        assert isinstance(entity, MovingEntity), f"MovingEntity '{entity_id}' not found in active scene"
        return float(entity.current_scale)

    def get_player_draw_shadow(self) -> bool:
        """Return whether the active player entity renders a ground drop shadow."""
        return bool(self._view.player.draw_shadow)

    def get_entity_draw_shadow(self, *, entity_id: str) -> bool:
        """Return whether a named moving entity renders a ground drop shadow."""
        from pacframework.core.scene.entities import MovingEntity

        entity = self._view.scene_manager.get_entity(entity_id=entity_id)
        assert isinstance(entity, MovingEntity), f"MovingEntity '{entity_id}' not found in active scene"
        return bool(entity.draw_shadow)

    def get_player_visual_offsets(self) -> tuple[float, float]:
        """Return the active player's effective (anchor_offset_y, elevation)."""
        return (float(self._view.player.anchor_offset_y), float(self._view.player.elevation))

    def get_entity_visual_offsets(self, *, entity_id: str) -> tuple[float, float]:
        """Return a named entity's effective (anchor_offset_y, elevation)."""
        entity = self._view.scene_manager.get_entity(entity_id=entity_id)
        assert entity is not None, f"Entity '{entity_id}' not found in active scene"
        return (float(entity.anchor_offset_y), float(entity.elevation))

    def get_entity_ground_pivot(self, *, entity_id: str) -> int:
        """Return a named entity's integer ground pivot Y coordinate."""
        entity = self._view.scene_manager.get_entity(entity_id=entity_id)
        assert entity is not None, f"Entity '{entity_id}' not found in active scene"
        return int(entity.get_ground_pivot())

    def get_player_action(self) -> str:
        """Return the player entity's effective animation action name (e.g. ``walk``, ``wait``, ``idle``)."""
        player = self._view.player
        if player.current_action is not None:
            return player.current_action
        return "walk" if player.is_moving else "wait"

    def get_player_facing(self) -> str:
        """Return the player entity's current cardinal facing direction string (north/south/east/west)."""
        return Direction.from_radians(angle_rad=self._view.player.facing_angle).value

    def get_gui_camera_state(self) -> tuple[Point, float]:
        """Return the GUI camera center position and zoom factor."""
        gui_cam = self._view.viewport_coordinator.gui_camera
        assert gui_cam is not None, "GUI camera is not initialized"
        pos = gui_cam.position
        return Point(x=float(pos[0]), y=float(pos[1])), float(gui_cam.zoom)

    def get_visible_drawable_ids(self) -> list[str]:
        """Return IDs of scene drawables currently visible after visible_if evaluation, sorted by Y-depth descending."""
        scene = self._view.scene_manager.current_scene
        assert scene is not None, "No active scene loaded"
        visible_items: list[tuple[float, str]] = []
        for model, renderer in self._view.scene_section._scenery_renderers:
            if not evaluate_condition(
                condition=model.visible_if,
                evaluator=self._view.scene_manager.condition_evaluator,
            ):
                continue
            drawable_id = model.id or ""
            if drawable_id:
                visible_items.append((float(renderer.get_ground_pivot()), drawable_id))
        visible_items.sort(key=lambda pair: pair[0], reverse=True)
        return [item_id for _, item_id in visible_items]

    def get_drawable_flip_state(
        self,
        *,
        drawing_id: str,
    ) -> tuple[bool, bool, tuple[int, int, int, int] | None]:
        """Return (is_flipped_x, is_flipped_y, texture_vertex_order) for a static or moving drawable."""
        from pacframework.rendering.drawables.moving_image import MovingImageDrawable
        from pacframework.rendering.drawables.static_image import StaticImageDrawable

        for model, renderer in self._view.scene_section._scenery_renderers:
            if model.id == drawing_id and isinstance(renderer, (StaticImageDrawable, MovingImageDrawable)):
                tex = renderer._texture
                vertex_order = tex._vertex_order if tex is not None else None
                return (renderer.model.is_flipped_x, renderer.model.is_flipped_y, vertex_order)
        raise AssertionError(f"Static/Moving drawable '{drawing_id}' not found in active scene")

    def _render_if_headed(self) -> None:
        if self._headed and self._window is not None:
            self._window.dispatch_events()
            self._view.on_draw()
            self._window.flip()
