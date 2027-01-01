"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import logging
from collections.abc import Callable
from typing import Any, Literal

import arcade

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    ItemSelectedEvent,
    SceneChangedEvent,
    ToggleDebugModeRequestedEvent,
)
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Drawable, Point, Polygon
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import DrawingModel, SceneryLayerModel
from pacframework.core.scene.scene_manager import SceneManager, evaluate_condition
from pacframework.presentation.camera_controller import CameraControllerProtocol
from pacframework.presentation.interactions.scene_interaction_handler import SceneInteractionHandler
from pacframework.presentation.rendering.parallax_scenery_renderer import ParallaxSceneryRenderer
from pacframework.presentation.ui.scene_debug_renderer import SceneDebugRenderer
from pacframework.rendering.drawables.player import PlayerDrawable

logger = logging.getLogger(__name__)


class SceneSection(arcade.Section):
    """Arcade Section coordinating scene layer rendering, player updates, walkbox debug, and mouse clicks."""

    def __init__(
        self,
        *,
        scene_manager: SceneManager,
        player: PlayerCharacterEntity,
        width: int = 800,
        height: int = 600,
        camera_controller: CameraControllerProtocol,
        event_bus: EventBus,
        interaction_mode: Literal["single_click", "two_button"] = "two_button",
        walk_to_on_look: bool = False,
    ) -> None:
        """Initialize SceneSection.

        Args:
            scene_manager: SceneManager instance.
            player: PlayerCharacterEntity instance.
            width: Viewport width.
            height: Viewport height.
            camera_controller: CameraController instance for parallax calculations.
            event_bus: EventBus instance for reactive item selection.
        """
        try:
            super().__init__(left=0, bottom=0, width=width, height=height)
        except RuntimeError:
            self._left = 0
            self._bottom = 0
            self._width = width
            self._height = height
            self._modal = False
            self._enabled = True

        self.scene_manager: SceneManager = scene_manager
        self.player: PlayerCharacterEntity = player
        self.camera_controller: CameraControllerProtocol = camera_controller
        self.event_bus: EventBus = event_bus
        self.player_drawable: PlayerDrawable = PlayerDrawable(player=player)
        self.scene_manager.register_entity(entity_id="player", entity=player)
        self.selected_item_id: str | None = None

        self.event_bus.subscribe(event_type=ItemSelectedEvent, handler=self._handle_item_selected)
        self.event_bus.subscribe(event_type=ClearSelectedItemRequestedEvent, handler=self._handle_clear_selected_item)
        self.event_bus.subscribe(event_type=ToggleDebugModeRequestedEvent, handler=self._handle_toggle_debug_mode)
        self.event_bus.subscribe(event_type=SceneChangedEvent, handler=self._handle_scene_changed)

        # Collaborators
        self._parallax_renderer: ParallaxSceneryRenderer = ParallaxSceneryRenderer(
            assets_path=self.scene_manager.assets_path,
            condition_evaluator=self.scene_manager.condition_evaluator,
        )
        self._interaction_handler: SceneInteractionHandler = SceneInteractionHandler(
            scene_manager=self.scene_manager,
            player=self.player,
            event_bus=self.event_bus,
            walkboxes_provider=self._get_walkboxes_data,
            selected_item_id_provider=lambda: self.selected_item_id,
            interaction_mode=interaction_mode,
            walk_to_on_look=walk_to_on_look,
        )
        self.debug_mode: bool = False
        self._debug_renderer: SceneDebugRenderer = SceneDebugRenderer(scene_manager=scene_manager)

        # Caching structures for scenery renderers and scenes
        self._cached_scene_id: str | None = None
        self._scene_assets_cache: dict[str, dict[str, Any]] = {}
        self._scenery_renderers: list[tuple[DrawingModel, Drawable]] = []

    @property
    def _background_texture(self) -> arcade.Texture | None:
        """Compatibility property for background texture."""
        return self._parallax_renderer.background_texture

    @_background_texture.setter
    def _background_texture(self, texture: arcade.Texture | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._parallax_renderer.background_texture = texture

    @property
    def _foreground_texture(self) -> arcade.Texture | None:
        """Compatibility property for foreground texture."""
        return self._parallax_renderer.foreground_texture

    @_foreground_texture.setter
    def _foreground_texture(self, texture: arcade.Texture | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._parallax_renderer.foreground_texture = texture

    @property
    def _layer_textures(self) -> list[tuple[SceneryLayerModel, arcade.Texture]]:
        """Compatibility property for parallax layer textures."""
        return self._parallax_renderer.layer_textures

    @_layer_textures.setter
    def _layer_textures(self, layers: list[tuple[SceneryLayerModel, arcade.Texture]]) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._parallax_renderer.layer_textures = layers

    def _resolve_texture(self, *, rel_path: str | None) -> arcade.Texture | None:
        """Resolve a relative image path against assets_path and load Texture."""
        return self._parallax_renderer.resolve_texture(rel_path=rel_path)

    def _re_register_cached_entities(self) -> None:
        """Re-register cached scenery entities into SceneManager on scene reactivation."""
        for _d, renderer in self._scenery_renderers:
            renderer.ensure_entity()

    def _load_new_scene_assets(self, *, scene: Any) -> None:
        """Load and cache textures and renderers for a newly visited scene."""
        self._parallax_renderer.load_scene_textures(
            scene=scene,
            scene_bundle_dir=self.scene_manager.current_scene_bundle_dir,
        )

        self._scenery_renderers = []
        for d in scene.scenery.drawings:
            try:
                renderer = drawable_registry.create(config=d, scene_manager=self.scene_manager)
                renderer.ensure_entity()
                self._scenery_renderers.append((d, renderer))
            except Exception:
                logger.exception("Failed to create renderer for drawing %s", d.id or d)

        self._scene_assets_cache[scene.id] = {
            "bg": self._parallax_renderer.background_texture,
            "fg": self._parallax_renderer.foreground_texture,
            "layers": self._parallax_renderer.layer_textures,
            "renderers": self._scenery_renderers,
        }

    def _update_scene_assets(self) -> None:
        """Update cached background, foreground, parallax layers and scenery renderers for the current scene."""
        scene = self.scene_manager.current_scene
        if not scene:
            self._cached_scene_id = None
            self._parallax_renderer.clear()
            self._scenery_renderers = []
            return

        if self._cached_scene_id == scene.id:
            self._re_register_cached_entities()
            return

        self._cached_scene_id = scene.id

        if scene.id in self._scene_assets_cache:
            cached = self._scene_assets_cache[scene.id]
            self._parallax_renderer.background_texture = cached["bg"]
            self._parallax_renderer.foreground_texture = cached["fg"]
            self._parallax_renderer.layer_textures = cached["layers"]
            self._scenery_renderers = cached["renderers"]
            self._re_register_cached_entities()
            return

        self._load_new_scene_assets(scene=scene)

    def draw_layers(self, *, filter_fn: Callable[[int], bool]) -> None:
        """Render parallax layers matching the given z-index filter.

        Args:
            filter_fn: Callable returning True if the layer's z_index should be drawn.
        """
        self._parallax_renderer.draw_layers(
            scene=self.scene_manager.current_scene,
            camera_controller=self.camera_controller,
            filter_fn=filter_fn,
            viewport_width=float(self.width),
            viewport_height=float(self.height),
        )

    def draw_background(self, *, screen_width: int, screen_height: int) -> None:
        """Render the scene background layer.

        Args:
            screen_width: Fallback width if world bounds are absent.
            screen_height: Fallback height if world bounds are absent.
        """
        self._parallax_renderer.draw_background(
            scene=self.scene_manager.current_scene,
            screen_width=screen_width,
            screen_height=screen_height,
        )

    def draw_foreground(self, *, screen_width: int, screen_height: int) -> None:
        """Render the scene foreground layer (on top of player).

        Args:
            screen_width: Fallback width if world bounds are absent.
            screen_height: Fallback height if world bounds are absent.
        """
        self._parallax_renderer.draw_foreground(
            scene=self.scene_manager.current_scene,
            screen_width=screen_width,
            screen_height=screen_height,
        )

    def draw_debug(self) -> None:
        """Render debug overlays (walkbox and hotspot outlines)."""
        scene = self.scene_manager.current_scene
        if not self.debug_mode or not scene:
            return
        self._debug_renderer.draw_debug(scene=scene)

    def on_draw(self) -> None:
        """Render background layers, gameplay objects, foreground layers, and debug overlays."""
        self._update_scene_assets()
        width_int = int(self.width)
        height_int = int(self.height)

        # 1. Negative Z-Index Parallax Layers (z < 0)
        self.draw_layers(filter_fn=lambda z: z < 0)

        # 2. Standard Background layer (fallback/legacy)
        self.draw_background(screen_width=width_int, screen_height=height_int)

        # 3. Gather gameplay drawables (player + visible scenery drawings from cache)
        drawables: list[Drawable] = [self.player_drawable]

        for model, renderer in self._scenery_renderers:
            if evaluate_condition(condition=model.visible_if, evaluator=self.scene_manager.condition_evaluator):
                drawables.append(renderer)

        # Sort drawables by ground pivot
        drawables.sort(key=lambda d: d.get_ground_pivot(), reverse=True)

        # Draw all gameplay objects
        for drawable in drawables:
            drawable.draw()

        # 4. Standard Foreground layer (fallback/legacy)
        self.draw_foreground(screen_width=width_int, screen_height=height_int)

        # 5. Positive Z-Index Parallax Layers (z > 0)
        self.draw_layers(filter_fn=lambda z: z > 0)

        # 6. Debug outlines
        self.draw_debug()

    def _get_walkboxes_data(self) -> list[Polygon] | None:
        """Extract active walkbox polygons from current scene definition."""
        return self.scene_manager.get_active_walkboxes()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle click events: hotspot activation or player pathfinding walk.

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        self._update_scene_assets()
        self._interaction_handler.handle_mouse_press(
            position=Point(x=x, y=y),
            button=button,
            modifiers=modifiers,
        )

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.debug_mode = not self.debug_mode

    def _handle_item_selected(self, event: ItemSelectedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle ItemSelectedEvent from EventBus to track selected inventory item."""
        self.selected_item_id = event.item_id

    def _handle_clear_selected_item(self, event: ClearSelectedItemRequestedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle ClearSelectedItemRequestedEvent from EventBus to clear selected inventory item."""
        self.selected_item_id = None

    def _handle_toggle_debug_mode(self, event: ToggleDebugModeRequestedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle ToggleDebugModeRequestedEvent from EventBus to toggle debug overlay."""
        self.debug_mode = not self.debug_mode

    def _handle_scene_changed(self, event: SceneChangedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle SceneChangedEvent from EventBus to invalidate and update scene assets reactively."""
        self._cached_scene_id = None
        self._update_scene_assets()

    def get_drawing_positions(self) -> dict[str, Point]:
        """Collect current real-time world positions of active scenery drawings.

        Returns:
            Dictionary mapping drawing IDs to their Point positions.
        """
        return {
            model.id: renderer.position
            for model, renderer in self._scenery_renderers
            if model.id and renderer.position is not None
        }

    def update(self, *, delta_time: float) -> None:
        """Update updatable scenery renderers in the active scene.

        Args:
            delta_time: Time elapsed since the last frame in seconds.
        """
        for _model, renderer in self._scenery_renderers:
            renderer.update(delta_time=delta_time)


__all__ = [
    "SceneSection",
]
