"""Scenery layer texture loader and renderer for the visual scene editor."""

from pathlib import Path
from typing import TYPE_CHECKING

import arcade

if TYPE_CHECKING:
    from pacframework.editor.canvas.viewport_camera import EditorCamera
    from pacframework.editor.state.editor_context import EditorContext


class SceneryLayerRenderer:
    """Handles path resolution, texture caching, and world-to-screen rendering of scene layers."""

    def __init__(self, *, context: "EditorContext") -> None:
        """Initialize SceneryLayerRenderer with active EditorContext.

        Args:
            context: The EditorContext providing scene model and backing file path.
        """
        self._context = context
        self._bg_texture: arcade.Texture | None = None
        self._fg_texture: arcade.Texture | None = None
        self.reload_textures()

    @property
    def background_texture(self) -> arcade.Texture | None:
        """Loaded background texture, if any."""
        return self._bg_texture

    @property
    def foreground_texture(self) -> arcade.Texture | None:
        """Loaded foreground texture, if any."""
        return self._fg_texture

    def _resolve_texture(self, *, rel_path: str | None) -> arcade.Texture | None:
        """Resolve an image path against scene directory, parents, and cwd, then load texture."""
        if not rel_path:
            return None

        p = Path(rel_path)
        candidates: list[Path] = [p]
        if self._context.file_path is not None:
            scene_dir = self._context.file_path.parent
            candidates.append(scene_dir / p)
            for parent in scene_dir.parents:
                candidates.append(parent / p)
        candidates.append(Path.cwd() / p)

        for candidate in candidates:
            if candidate.is_file():
                try:
                    return arcade.load_texture(str(candidate))
                except Exception:
                    return None
        return None

    def reload_textures(self) -> None:
        """Reload background and foreground textures from active scene definition."""
        scenery = self._context.scene.scenery
        self._bg_texture = self._resolve_texture(rel_path=scenery.background_image)
        self._fg_texture = self._resolve_texture(rel_path=scenery.foreground_image)

    def draw_background(self, *, camera: "EditorCamera") -> None:
        """Draw background texture projected through camera.

        Args:
            camera: Viewport camera with world-to-screen projection.
        """
        if self._bg_texture is None:
            return
        self._draw_texture(texture=self._bg_texture, camera=camera)

    def draw_foreground(self, *, camera: "EditorCamera") -> None:
        """Draw foreground texture projected through camera.

        Args:
            camera: Viewport camera with world-to-screen projection.
        """
        if self._fg_texture is None:
            return
        self._draw_texture(texture=self._fg_texture, camera=camera)

    @staticmethod
    def _draw_texture(*, texture: arcade.Texture, camera: "EditorCamera") -> None:
        """Render a single texture anchored at world (0, 0) bottom-left."""
        tex_w = texture.width
        tex_h = texture.height
        center_wx = tex_w / 2.0
        center_wy = tex_h / 2.0
        screen_cx, screen_cy = camera.world_to_screen(world_x=center_wx, world_y=center_wy)
        scaled_w = tex_w * camera.zoom
        scaled_h = tex_h * camera.zoom
        arcade.draw_texture_rect(
            texture=texture,
            rect=arcade.XYWH(screen_cx, screen_cy, scaled_w, scaled_h),
        )
