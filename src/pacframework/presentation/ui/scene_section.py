"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import contextlib
import logging
from collections.abc import Callable
from typing import Any

import arcade

from pacframework.core.events import ItemSelectedEvent, ToggleDebugModeRequestedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Drawable, Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.rendering.drawables.player import PlayerDrawable

logger = logging.getLogger(__name__)


class SceneSection(arcade.Section):
    """Arcade Section handling scene layer rendering, player updates, walkbox debug, and hotspot clicks."""

    def __init__(
        self,
        *,
        scene_manager: SceneManager,
        player: PlayerCharacterEntity | None = None,
        width: int = 800,
        height: int = 600,
        camera_controller: Any | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        """Initialize SceneSection.

        Args:
            scene_manager: SceneManager instance.
            player: PlayerCharacterEntity instance.
            width: Viewport width.
            height: Viewport height.
            camera_controller: Optional CameraController instance for parallax calculations.
            event_bus: Optional EventBus instance for reactive item selection.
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
        self.player: PlayerCharacterEntity | None = player
        self.camera_controller: Any | None = camera_controller
        self.event_bus: EventBus | None = event_bus
        self.player_drawable: PlayerDrawable | None = PlayerDrawable(player=player) if player else None
        if player:
            self.scene_manager.register_entity(entity_id="player", entity=player)
        self.on_hotspot_action: Callable[[HotspotModel, str | None], None] | None = None
        self.get_selected_item: Callable[[], str | None] | None = None
        self.selected_item: str | None = None

        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=ItemSelectedEvent,
                handler=self._handle_item_selected,
            )
            self.event_bus.subscribe(
                event_type=ToggleDebugModeRequestedEvent,
                handler=self._handle_toggle_debug_mode,
            )

        from pacframework.core.scene.models import DrawingModel, SceneryLayerModel

        # Caching structures for rendering
        self._cached_scene_id: str | None = None
        self._scene_assets_cache: dict[str, dict[str, Any]] = {}
        self._background_texture: arcade.Texture | None = None
        self._foreground_texture: arcade.Texture | None = None
        self._layer_textures: list[tuple[SceneryLayerModel, arcade.Texture]] = []
        self._scenery_renderers: list[tuple[DrawingModel, Drawable]] = []
        self.debug_mode: bool = False

    def _resolve_texture(self, *, rel_path: str | None) -> arcade.Texture | None:
        """Resolve a relative image path against assets_path and load Texture."""
        if not rel_path:
            return None
        from pathlib import Path

        p = Path(rel_path)
        candidates = [
            p,
            Path(self.scene_manager.assets_path) / p,
        ]
        if len(p.parts) > 1:
            candidates.append(Path(self.scene_manager.assets_path) / Path(*p.parts[1:]))

        img_path = next((c for c in candidates if c.exists()), candidates[0])
        return arcade.load_texture(img_path) if img_path.exists() else None

    def _re_register_cached_entities(self) -> None:
        """Re-register cached scenery entities into SceneManager on scene reactivation."""
        for _d, renderer in self._scenery_renderers:
            ensure_fn = getattr(renderer, "_ensure_entity", getattr(renderer, "_ensure_character", None))
            if callable(ensure_fn):
                ensure_fn()

    def _load_new_scene_assets(self, *, scene: Any) -> None:
        """Load and cache textures and renderers for a newly visited scene."""
        self._background_texture = self._resolve_texture(rel_path=scene.scenery.background_image)
        self._foreground_texture = self._resolve_texture(rel_path=scene.scenery.foreground_image)

        self._layer_textures = []
        for layer_model in getattr(scene.scenery, "layers", []):
            tex = self._resolve_texture(rel_path=layer_model.image)
            if tex:
                self._layer_textures.append((layer_model, tex))

        from pacframework.core.registries.drawable import drawable_registry

        self._scenery_renderers = []
        for d in scene.scenery.drawings:
            try:
                renderer = drawable_registry.create(config=d, scene_manager=self.scene_manager)
                ensure_fn = getattr(renderer, "_ensure_entity", getattr(renderer, "_ensure_character", None))
                if callable(ensure_fn):
                    ensure_fn()
                self._scenery_renderers.append((d, renderer))
            except Exception:
                logger.exception("Failed to create renderer for drawing %s", getattr(d, "id", d))

        self._scene_assets_cache[scene.id] = {
            "bg": self._background_texture,
            "fg": self._foreground_texture,
            "layers": self._layer_textures,
            "renderers": self._scenery_renderers,
        }

    def _update_scene_assets(self) -> None:
        """Update cached background, foreground, parallax layers and scenery renderers for the current scene."""
        scene = self.scene_manager.current_scene
        if not scene:
            self._cached_scene_id = None
            self._background_texture = None
            self._foreground_texture = None
            self._layer_textures = []
            self._scenery_renderers = []
            return

        if self._cached_scene_id == scene.id:
            self._re_register_cached_entities()
            return

        self._cached_scene_id = scene.id

        if scene.id in self._scene_assets_cache:
            cached = self._scene_assets_cache[scene.id]
            self._background_texture = cached["bg"]
            self._foreground_texture = cached["fg"]
            self._layer_textures = cached["layers"]
            self._scenery_renderers = cached["renderers"]
            self._re_register_cached_entities()
            return

        self._load_new_scene_assets(scene=scene)

    def draw_layers(self, *, filter_fn: Callable[[int], bool]) -> None:
        """Render parallax layers matching the given z-index filter.

        Args:
            filter_fn: Callable returning True if the layer's z_index should be drawn.
        """
        scene = self.scene_manager.current_scene
        if not scene:
            return

        from pacframework.core.scene.scene_manager import evaluate_condition

        if self.camera_controller and hasattr(self.camera_controller, "get_position"):
            cam_pos = self.camera_controller.get_position()
            cam_x, cam_y = float(cam_pos.x), float(cam_pos.y)
        else:
            cam_x, cam_y = (self.width / 2.0, self.height / 2.0)

        # Sort matching layers by z_index ascending
        matching = [
            (model, tex)
            for model, tex in self._layer_textures
            if filter_fn(model.z_index)
            and evaluate_condition(condition=model.visible_if, evaluator=self.scene_manager.condition_evaluator)
        ]
        matching.sort(key=lambda item: item[0].z_index)

        for model, texture in matching:
            try:
                # Calculate parallax offset
                offset_x = (cam_x - (self.width / 2.0)) * (1.0 - model.scroll_factor_x) + model.offset_x
                offset_y = (cam_y - (self.height / 2.0)) * (1.0 - model.scroll_factor_y) + model.offset_y

                # Base position
                base_w = float(texture.width)
                base_h = float(texture.height)

                if model.repeat_x and base_w > 0:
                    # Tile horizontally across the visible camera range
                    visible_min_x = cam_x - (self.width / 2.0)
                    visible_max_x = cam_x + (self.width / 2.0)

                    # Determine start tile
                    start_k = int((visible_min_x - offset_x) // base_w) - 1
                    end_k = int((visible_max_x - offset_x) // base_w) + 2

                    for k in range(start_k, end_k):
                        tile_x = offset_x + k * base_w
                        rect = arcade.rect.LBWH(tile_x, offset_y, base_w, base_h)
                        arcade.draw_texture_rect(texture, rect)
                else:
                    # Single texture draw
                    # If world_bounds exists and texture has no explicit offset, match world_bounds if appropriate
                    draw_w = base_w
                    draw_h = base_h
                    if (
                        abs(model.scroll_factor_x - 1.0) < 1e-6
                        and abs(model.scroll_factor_y - 1.0) < 1e-6
                        and scene.scenery.world_bounds
                        and model.offset_x == 0
                        and model.offset_y == 0
                    ):
                        draw_w = float(scene.scenery.world_bounds.width)
                        draw_h = float(scene.scenery.world_bounds.height)

                    rect = arcade.rect.LBWH(offset_x, offset_y, draw_w, draw_h)
                    arcade.draw_texture_rect(texture, rect)
            except Exception as e:
                logger.debug("Skipping layer draw (no window context or mock texture): %s", e)

    def draw_background(self, *, screen_width: int, screen_height: int) -> None:
        """Render the scene background layer.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        if self._background_texture:
            try:
                scene = self.scene_manager.current_scene
                if scene and scene.scenery.world_bounds:
                    bg_w = scene.scenery.world_bounds.width
                    bg_h = scene.scenery.world_bounds.height
                else:
                    bg_w = screen_width
                    bg_h = screen_height

                rect = arcade.rect.LBWH(0, 0, bg_w, bg_h)
                arcade.draw_texture_rect(self._background_texture, rect)
            except RuntimeError as e:
                logger.debug("Skipping draw_background (no window context): %s", e)

    def draw_foreground(self, *, screen_width: int, screen_height: int) -> None:
        """Render the scene foreground layer (on top of player).

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        if self._foreground_texture:
            try:
                scene = self.scene_manager.current_scene
                if scene and scene.scenery.world_bounds:
                    fg_w = scene.scenery.world_bounds.width
                    fg_h = scene.scenery.world_bounds.height
                else:
                    fg_w = screen_width
                    fg_h = screen_height

                rect = arcade.rect.LBWH(0, 0, fg_w, fg_h)
                arcade.draw_texture_rect(self._foreground_texture, rect)
            except RuntimeError as e:
                logger.debug("Skipping draw_foreground (no window context): %s", e)

    def _draw_debug_walkbox(self, *, walkbox: Any) -> None:
        if len(walkbox.vertices) < 3:
            return
        points = [(float(p.x), float(p.y)) for p in walkbox.vertices]
        arcade.draw_polygon_outline(points, arcade.color.LIME, 2.0)
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        arcade.draw_text("WALKBOX", cx, cy, arcade.color.LIME, 12, anchor_x="center", anchor_y="center")

    def _resolve_hotspot_debug_points(self, *, hotspot: Any) -> list[tuple[float, float]] | None:
        offset_x, offset_y = 0.0, 0.0
        entity = None
        if hotspot.target_entity_id:
            entity = self.scene_manager.get_entity(entity_id=hotspot.target_entity_id)
            if entity:
                offset_x, offset_y = float(entity.x), float(entity.y)

        if hotspot.polygon and len(hotspot.polygon.vertices) >= 3:
            return [(float(p.x) + offset_x, float(p.y) + offset_y) for p in hotspot.polygon.vertices]

        if not entity:
            return None

        bbox = None
        if hasattr(entity, "get_relative_bounding_box") and callable(entity.get_relative_bounding_box):
            with contextlib.suppress(Exception):
                bbox = entity.get_relative_bounding_box()

        if isinstance(bbox, (tuple, list)) and len(bbox) == 4:
            min_x, min_y, max_x, max_y = bbox
        else:
            r = float(getattr(entity, "radius", 16.0))
            h = r * 4.0
            min_x, max_x, min_y, max_y = -r, r, 0.0, h

        return [
            (min_x + offset_x, min_y + offset_y),
            (max_x + offset_x, min_y + offset_y),
            (max_x + offset_x, max_y + offset_y),
            (min_x + offset_x, max_y + offset_y),
        ]

    def _draw_debug_hotspots(self, *, hotspots: list[Any]) -> None:
        from pacframework.core.scene.scene_manager import evaluate_condition

        for hotspot in hotspots:
            if not evaluate_condition(condition=hotspot.visible_if, evaluator=self.scene_manager.condition_evaluator):
                continue

            points = self._resolve_hotspot_debug_points(hotspot=hotspot)
            if not points:
                continue

            arcade.draw_polygon_outline(points, arcade.color.CYAN, 2.0)
            cx = sum(p[0] for p in points) / len(points)
            cy = sum(p[1] for p in points) / len(points)
            label = f"{hotspot.id} ({hotspot.name})" if hotspot.name else hotspot.id
            arcade.draw_text(label, cx, cy, arcade.color.CYAN, 11, anchor_x="center", anchor_y="center")

    def _draw_debug_obstacles(self) -> None:
        for obs in self.scene_manager.get_active_obstacles():
            if len(obs.vertices) >= 3:
                obs_points = [(float(p.x), float(p.y)) for p in obs.vertices]
                arcade.draw_polygon_outline(obs_points, arcade.color.RED, 2.0)
                obs_cx = sum(p[0] for p in obs_points) / len(obs_points)
                obs_cy = sum(p[1] for p in obs_points) / len(obs_points)
                arcade.draw_text("OBSTACLE", obs_cx, obs_cy, arcade.color.RED, 9, anchor_x="center", anchor_y="center")

    def draw_debug(self) -> None:
        """Render debug overlays (walkbox and hotspot outlines)."""
        scene = self.scene_manager.current_scene
        if not self.debug_mode or not scene:
            return

        try:
            self._draw_debug_walkbox(walkbox=scene.player.walkbox)
            self._draw_debug_hotspots(hotspots=scene.hotspots)
            self._draw_debug_obstacles()
        except RuntimeError as e:
            logger.debug("Skipping draw_debug (no window context): %s", e)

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
        from pacframework.core.scene.scene_manager import evaluate_condition

        drawables: list[Drawable] = []
        if self.player_drawable:
            drawables.append(self.player_drawable)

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

    def _get_walkbox_data(self) -> Polygon | None:
        """Extract walkbox polygon from current scene definition."""
        if self.scene_manager.current_scene:
            return self.scene_manager.current_scene.player.walkbox
        return None


    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle click events: hotspot activation or player pathfinding walk.

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        self._update_scene_assets()
        click_pos = Point(x=x, y=y)
        hotspot = self.scene_manager.get_hotspot_at(position=click_pos)
        if hotspot:
            logger.info("Clicked hotspot: %s (%s)", hotspot.id, hotspot.name)

            walk_to = self.scene_manager.get_resolved_walk_to(hotspot=hotspot)
            walkbox = self._get_walkbox_data()
            selected_item = (
                self.selected_item
                if self.selected_item is not None
                else (self.get_selected_item() if self.get_selected_item else None)
            )

            def execute_action() -> None:
                if self.on_hotspot_action:
                    self.on_hotspot_action(hotspot, selected_item)

            obstacles = self.scene_manager.get_active_obstacles()
            if walk_to:
                self.player.set_destination(
                    target=walk_to, walkbox=walkbox, on_arrival=execute_action, obstacles=obstacles
                ) if self.player else execute_action()
            else:
                execute_action()

        elif self.scene_manager.is_walkable(position=click_pos):
            logger.info("Clicked walkable area at (%s, %s)", x, y)
            if self.player:
                walkbox = self._get_walkbox_data()
                obstacles = self.scene_manager.get_active_obstacles()
                self.player.set_destination(target=click_pos, walkbox=walkbox, obstacles=obstacles)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.debug_mode = not self.debug_mode

    def _handle_item_selected(self, event: ItemSelectedEvent) -> None:
        """Handle ItemSelectedEvent from EventBus to track selected inventory item."""
        self.selected_item = event.item_id

    def _handle_toggle_debug_mode(self, event: ToggleDebugModeRequestedEvent) -> None:
        """Handle ToggleDebugModeRequestedEvent from EventBus to toggle debug overlay."""
        self.debug_mode = not self.debug_mode
