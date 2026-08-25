"""Scene Section — Manages scene rendering and interaction within an Arcade View."""

import logging
from collections.abc import Callable

import arcade

from pacframework.core.json.models import HotspotModel
from pacframework.core.navigation.geometry import Drawable, Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.rendering.drawables.player import PlayerDrawable

logger = logging.getLogger(__name__)


class SceneSection(arcade.Section):
    """Arcade Section handling scene layer rendering, player updates, walkbox debug, and hotspot clicks."""

    def __init__(
        self,
        scene_manager: SceneManager,
        player: PlayerCharacterEntity | None = None,
        width: int = 800,
        height: int = 600,
    ) -> None:
        """Initialize SceneSection.

        Args:
            scene_manager: SceneManager instance.
            player: PlayerCharacterEntity instance.
            width: Viewport width.
            height: Viewport height.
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
        self.player_drawable: PlayerDrawable | None = PlayerDrawable(player) if player else None
        if player:
            self.scene_manager.register_entity("player", player)
        self.on_hotspot_action: Callable[[HotspotModel, str | None], None] | None = None
        self.get_selected_item: Callable[[], str | None] | None = None

        from pacframework.core.json.models import DrawingModel

        # Caching structures for rendering
        self._cached_scene_id: str | None = None
        self._background_texture: arcade.Texture | None = None
        self._foreground_texture: arcade.Texture | None = None
        self._scenery_renderers: list[tuple[DrawingModel, Drawable]] = []
        self.debug_mode: bool = False

    def _update_scene_assets(self) -> None:
        """Update cached background, foreground textures and scenery renderers for the current scene."""
        scene = self.scene_manager.current_scene
        if not scene:
            self._cached_scene_id = None
            self._background_texture = None
            self._foreground_texture = None
            self._scenery_renderers = []
            return

        if self._cached_scene_id == scene.id:
            return  # Already up to date

        self._cached_scene_id = scene.id

        # Load background texture
        from pathlib import Path

        bg_rel_path = scene.scenery.background_image
        if bg_rel_path:
            p = Path(bg_rel_path)
            # Try direct relative path or strip leading component (e.g. 'assets/')
            candidates = [self.scene_manager.assets_path / p]
            if len(p.parts) > 1:
                candidates.append(self.scene_manager.assets_path / Path(*p.parts[1:]))

            bg_path = next((c for c in candidates if c.exists()), candidates[0])
            self._background_texture = arcade.load_texture(bg_path) if bg_path.exists() else None
        else:
            self._background_texture = None

        # Load foreground texture
        fg_rel_path = scene.scenery.foreground_image
        if fg_rel_path:
            p = Path(fg_rel_path)
            candidates = [self.scene_manager.assets_path / p]
            if len(p.parts) > 1:
                candidates.append(self.scene_manager.assets_path / Path(*p.parts[1:]))

            fg_path = next((c for c in candidates if c.exists()), candidates[0])
            self._foreground_texture = arcade.load_texture(fg_path) if fg_path.exists() else None
        else:
            self._foreground_texture = None

        from pacframework.core.components.drawable import drawable_registry
        from pacframework.core.json.models import DrawingModel

        self._scenery_renderers: list[tuple[DrawingModel, Drawable]] = []
        for d in scene.scenery.drawings:
            try:
                renderer = drawable_registry.create(d, scene_manager=self.scene_manager)
                ensure_fn = getattr(renderer, "_ensure_entity", getattr(renderer, "_ensure_character", None))
                if callable(ensure_fn):
                    ensure_fn()
                self._scenery_renderers.append((d, renderer))
            except Exception as e:
                logger.error("Failed to create renderer for drawing %s: %s", getattr(d, "id", d), e)

    def draw_background(self, screen_width: int, screen_height: int) -> None:
        """Render the scene background layer."""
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

    def draw_foreground(self, screen_width: int, screen_height: int) -> None:
        """Render the scene foreground layer (on top of player)."""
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

    def draw_debug(self) -> None:
        """Render debug overlays (walkbox and hotspot outlines)."""
        scene = self.scene_manager.current_scene
        if not self.debug_mode or not scene:
            return

        try:
            # Draw walkbox outline (lime)
            walkbox = scene.player.walkbox
            if len(walkbox.vertices) >= 3:
                points = [(float(p.x), float(p.y)) for p in walkbox.vertices]
                arcade.draw_polygon_outline(points, arcade.color.LIME, 2.0)
                cx = sum(p[0] for p in points) / len(points)
                cy = sum(p[1] for p in points) / len(points)
                arcade.draw_text("WALKBOX", cx, cy, arcade.color.LIME, 12, anchor_x="center", anchor_y="center")

            # Draw hotspot outlines (cyan)
            from pacframework.core.scene.scene_manager import evaluate_condition

            for hotspot in scene.hotspots:
                if not evaluate_condition(hotspot.visible_if, self.scene_manager.condition_evaluator):
                    continue
                polygon = hotspot.polygon
                offset_x = 0.0
                offset_y = 0.0
                entity = None
                if hotspot.target_entity_id:
                    entity = self.scene_manager.get_entity(hotspot.target_entity_id)
                    if entity:
                        offset_x = float(entity.x)
                        offset_y = float(entity.y)

                if polygon and len(polygon.vertices) >= 3:
                    points = [(float(p.x) + offset_x, float(p.y) + offset_y) for p in polygon.vertices]
                elif entity:
                    # Use dynamic relative bounding box
                    bbox = None
                    if hasattr(entity, "get_relative_bounding_box") and callable(entity.get_relative_bounding_box):
                        try:
                            bbox = entity.get_relative_bounding_box()
                        except Exception:
                            bbox = None

                    if isinstance(bbox, (tuple, list)) and len(bbox) == 4:
                        min_x, min_y, max_x, max_y = bbox
                    else:
                        r = float(getattr(entity, "radius", 16.0))
                        h = r * 4.0
                        min_x, max_x, min_y, max_y = -r, r, 0.0, h

                    points = [
                        (min_x + offset_x, min_y + offset_y),
                        (max_x + offset_x, min_y + offset_y),
                        (max_x + offset_x, max_y + offset_y),
                        (min_x + offset_x, max_y + offset_y),
                    ]
                else:
                    continue

                arcade.draw_polygon_outline(points, arcade.color.CYAN, 2.0)
                cx = sum(p[0] for p in points) / len(points)
                cy = sum(p[1] for p in points) / len(points)
                label = hotspot.id
                if hotspot.name:
                    label += f" ({hotspot.name})"
                arcade.draw_text(label, cx, cy, arcade.color.CYAN, 11, anchor_x="center", anchor_y="center")

            # Draw obstacle outlines (red)
            for obs in self.scene_manager.get_active_obstacles():
                if len(obs.vertices) >= 3:
                    obs_points = [(float(p.x), float(p.y)) for p in obs.vertices]
                    arcade.draw_polygon_outline(obs_points, arcade.color.RED, 2.0)
                    obs_cx = sum(p[0] for p in obs_points) / len(obs_points)
                    obs_cy = sum(p[1] for p in obs_points) / len(obs_points)
                    arcade.draw_text(
                        "OBSTACLE", obs_cx, obs_cy, arcade.color.RED, 9, anchor_x="center", anchor_y="center"
                    )
        except RuntimeError as e:
            logger.debug("Skipping draw_debug (no window context): %s", e)

    def on_draw(self) -> None:
        """Render background, player character, scenery drawings, foreground, and debug layers."""
        self._update_scene_assets()
        width_int = int(self.width)
        height_int = int(self.height)

        # 1. Background layer
        self.draw_background(width_int, height_int)

        # 2. Gather drawables (player + visible scenery drawings from cache)
        from pacframework.core.scene.scene_manager import evaluate_condition

        drawables: list[Drawable] = []
        if self.player_drawable:
            drawables.append(self.player_drawable)

        for model, renderer in self._scenery_renderers:
            if evaluate_condition(model.visible_if, self.scene_manager.condition_evaluator):
                drawables.append(renderer)

        # 3. Sort drawables by ground pivot
        drawables.sort(key=lambda d: d.get_ground_pivot(), reverse=True)

        # 4. Draw all objects in order
        for drawable in drawables:
            drawable.draw()

        # 5. Foreground layer
        self.draw_foreground(width_int, height_int)

        # 6. Debug outlines
        self.draw_debug()

    def _get_walkbox_data(self) -> Polygon | None:
        """Extract walkbox polygon from current scene definition."""
        if self.scene_manager.current_scene:
            return self.scene_manager.current_scene.player.walkbox
        return None

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click in scene section.

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.
        """
        self._update_scene_assets()
        hotspot = self.scene_manager.get_hotspot_at(x, y)
        if hotspot:
            logger.info("Clicked hotspot: %s (%s)", hotspot.id, hotspot.name)

            walk_to = self.scene_manager.get_resolved_walk_to(hotspot)
            walkbox = self._get_walkbox_data()
            selected_item = self.get_selected_item() if self.get_selected_item else None

            def execute_action() -> None:
                if self.on_hotspot_action:
                    self.on_hotspot_action(hotspot, selected_item)

            obstacles = self.scene_manager.get_active_obstacles()
            if walk_to:
                self.player.set_destination(
                    walk_to, walkbox, on_arrival=execute_action, obstacles=obstacles
                ) if self.player else execute_action()
            else:
                execute_action()

        elif self.scene_manager.is_walkable(x, y):
            logger.info("Clicked walkable area at (%s, %s)", x, y)
            if self.player:
                walkbox = self._get_walkbox_data()
                obstacles = self.scene_manager.get_active_obstacles()
                self.player.set_destination(Point(x=int(x), y=int(y)), walkbox, obstacles=obstacles)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle key press in scene section.

        Args:
            symbol: Key symbol.
            modifiers: Key modifiers.
        """
        if symbol in (arcade.key.F3, arcade.key.D):
            self.debug_mode = not self.debug_mode
