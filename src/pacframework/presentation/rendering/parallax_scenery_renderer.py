"""Parallax Scenery Renderer.

Handles texture loading, parallax offset calculations, tiling, and layered drawing
for scene backgrounds, foregrounds, and arbitrary parallax layers.
"""

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

import arcade

from pacframework.core.scene.models import SceneModel, SceneryLayerModel
from pacframework.core.scene.scene_manager import evaluate_condition
from pacframework.presentation.camera_controller import CameraControllerProtocol

logger = logging.getLogger(__name__)


class ParallaxSceneryRenderer:
    """Renders background, foreground, and parallax scenery layers."""

    def __init__(
        self,
        *,
        assets_path: Path | str,
        condition_evaluator: Callable[[str], Any] | None = None,
    ) -> None:
        """Initialize ParallaxSceneryRenderer.

        Args:
            assets_path: Root assets directory path.
            condition_evaluator: Evaluator for layer conditions (optional).
        """
        self.assets_path = Path(assets_path)
        self.condition_evaluator = condition_evaluator
        self._background_texture: arcade.Texture | None = None
        self._foreground_texture: arcade.Texture | None = None
        self._layer_textures: list[tuple[SceneryLayerModel, arcade.Texture]] = []

    @property
    def background_texture(self) -> arcade.Texture | None:
        """Get the cached background texture."""
        return self._background_texture

    @background_texture.setter
    def background_texture(self, texture: arcade.Texture | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set the cached background texture."""
        self._background_texture = texture

    @property
    def foreground_texture(self) -> arcade.Texture | None:
        """Get the cached foreground texture."""
        return self._foreground_texture

    @foreground_texture.setter
    def foreground_texture(self, texture: arcade.Texture | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set the cached foreground texture."""
        self._foreground_texture = texture

    @property
    def layer_textures(self) -> list[tuple[SceneryLayerModel, arcade.Texture]]:
        """Get the cached parallax layer models and textures."""
        return self._layer_textures

    @layer_textures.setter
    def layer_textures(self, layers: list[tuple[SceneryLayerModel, arcade.Texture]]) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set the cached parallax layer models and textures."""
        self._layer_textures = layers

    def resolve_texture(self, *, rel_path: str | None) -> arcade.Texture | None:
        """Resolve a relative image path against assets_path and load Texture.

        Args:
            rel_path: Relative path to the image asset.

        Returns:
            Loaded Texture or None if unresolved.
        """
        if not rel_path:
            return None

        p = Path(rel_path)
        base = self.assets_path
        candidates = [p, base / p] + ([base / Path(*p.parts[1:])] if len(p.parts) > 1 else [])
        img_path = next((c for c in candidates if c.exists()), candidates[0])
        return arcade.load_texture(img_path) if img_path.exists() else None

    def load_scene_textures(self, *, scene: SceneModel) -> None:
        """Load background, foreground, and parallax layer textures for a scene.

        Args:
            scene: The scene model containing scenery definition.
        """
        self._background_texture = self.resolve_texture(rel_path=scene.scenery.background_image)
        self._foreground_texture = self.resolve_texture(rel_path=scene.scenery.foreground_image)

        self._layer_textures = []
        for layer_model in scene.scenery.layers:
            tex = self.resolve_texture(rel_path=layer_model.image)
            if tex:
                self._layer_textures.append((layer_model, tex))

    def clear(self) -> None:
        """Clear all cached textures."""
        self._background_texture = None
        self._foreground_texture = None
        self._layer_textures = []

    def draw_layers(
        self,
        *,
        scene: SceneModel | None,
        camera_controller: CameraControllerProtocol,
        filter_fn: Callable[[int], bool],
        viewport_width: float,
        viewport_height: float,
    ) -> None:
        """Render parallax layers matching the given z-index filter.

        Args:
            scene: The active scene model.
            camera_controller: Camera controller providing position.
            filter_fn: Callable returning True if layer z_index should be drawn.
            viewport_width: Viewport width.
            viewport_height: Viewport height.
        """
        if not scene:
            return

        cam_pos = camera_controller.get_position()
        cam_x, cam_y = float(cam_pos.x), float(cam_pos.y)

        matching = [
            (model, tex)
            for model, tex in self._layer_textures
            if filter_fn(model.z_index)
            and evaluate_condition(condition=model.visible_if, evaluator=self.condition_evaluator)
        ]
        matching.sort(key=lambda item: item[0].z_index)

        target_height = (
            float(scene.scenery.world_bounds.height) if scene.scenery.world_bounds else float(viewport_height)
        )

        for model, texture in matching:
            try:
                offset_x = (cam_x - (viewport_width / 2.0)) * (1.0 - model.scroll_factor_x) + model.offset_x
                offset_y = (cam_y - (viewport_height / 2.0)) * (1.0 - model.scroll_factor_y) + model.offset_y

                scaled_w, scaled_h = self._compute_layer_draw_size(
                    texture_width=float(texture.width),
                    texture_height=float(texture.height),
                    target_height=target_height,
                )

                if model.repeat_x and scaled_w > 0:
                    visible_min_x = cam_x - (viewport_width / 2.0)
                    visible_max_x = cam_x + (viewport_width / 2.0)

                    start_k = int((visible_min_x - offset_x) // scaled_w) - 1
                    end_k = int((visible_max_x - offset_x) // scaled_w) + 2

                    for k in range(start_k, end_k):
                        tile_x = offset_x + k * scaled_w
                        rect = arcade.rect.LBWH(tile_x, offset_y, scaled_w, scaled_h)
                        arcade.draw_texture_rect(texture, rect)
                else:
                    draw_w, draw_h = scaled_w, scaled_h
                    if (
                        abs(model.scroll_factor_x - 1.0) < 1e-6
                        and abs(model.scroll_factor_y - 1.0) < 1e-6
                        and scene.scenery.world_bounds
                        and model.offset_x == 0
                        and model.offset_y == 0
                    ):
                        draw_w = float(scene.scenery.world_bounds.width)
                        draw_h = float(scene.scenery.world_bounds.height)
                    arcade.draw_texture_rect(texture, arcade.rect.LBWH(offset_x, offset_y, draw_w, draw_h))
            except Exception as e:
                logger.debug("Skipping layer draw (no window context or mock texture): %s", e)

    @staticmethod
    def _compute_layer_draw_size(
        *,
        texture_width: float,
        texture_height: float,
        target_height: float,
    ) -> tuple[float, float]:
        """Compute proportionally scaled (width, height) matching target_height."""
        if texture_height <= 0 or target_height <= 0:
            return (texture_width, texture_height)
        scale = target_height / texture_height
        return (texture_width * scale, target_height)

    def draw_background(self, *, scene: SceneModel | None, screen_width: int, screen_height: int) -> None:
        """Render the scene background layer.

        Args:
            scene: The active scene model.
            screen_width: Fallback width if world bounds are absent.
            screen_height: Fallback height if world bounds are absent.
        """
        if self._background_texture:
            try:
                bounds = scene.scenery.world_bounds if scene else None
                w = bounds.width if bounds else screen_width
                h = bounds.height if bounds else screen_height
                arcade.draw_texture_rect(self._background_texture, arcade.rect.LBWH(0, 0, w, h))
            except RuntimeError as e:
                logger.debug("Skipping draw_background (no window context): %s", e)

    def draw_foreground(self, *, scene: SceneModel | None, screen_width: int, screen_height: int) -> None:
        """Render the scene foreground layer (on top of player).

        Args:
            scene: The active scene model.
            screen_width: Fallback width if world bounds are absent.
            screen_height: Fallback height if world bounds are absent.
        """
        if self._foreground_texture:
            try:
                bounds = scene.scenery.world_bounds if scene else None
                w = bounds.width if bounds else screen_width
                h = bounds.height if bounds else screen_height
                arcade.draw_texture_rect(self._foreground_texture, arcade.rect.LBWH(0, 0, w, h))
            except RuntimeError as e:
                logger.debug("Skipping draw_foreground (no window context): %s", e)
