"""Manifest-based Sprite Sheet — Parser and texture supplier for custom JSON-defined layout spritesheets.

Provides parsing for sprite sheets defined via a JSON manifest matching sprite.schema.json,
allowing retrieval of individual animation frame sequences for all standard actions and directions.
"""

import logging
from pathlib import Path
from typing import Any

import arcade

from pacframework.core.json.loader import BINARY_IMAGE_EXTENSIONS, load_data_file
from pacframework.core.navigation.geometry import Direction
from pacframework.exceptions import ActionNotAvailableError
from pacframework.rendering.animation.models import (
    SpriteDefaultsModel,
    SpriteManifestModel,
    load_sprite_manifest_defaults,
)
from pacframework.rendering.animation.provider import AnimationAction, SpriteSheetAnimationProvider

logger = logging.getLogger(__name__)


class ManifestSpriteSheet(SpriteSheetAnimationProvider):
    """Parser and loader for YAML/JSON manifest-defined custom spritesheets."""

    def __init__(self, *, manifest_path: Path | str, assets_path: Path | None = None) -> None:
        """Initialize the manifest sprite sheet.

        Args:
            manifest_path: Path to the YAML or JSON manifest file.
            assets_path: Optional assets root directory fallback for manifest image resolution.
        """
        path = Path(manifest_path)
        if not path.is_file() or path.suffix.lower() in BINARY_IMAGE_EXTENSIONS:
            # Probe companion manifest extensions (.yaml, .yml, .json)
            for ext in (".yaml", ".yml", ".json"):
                candidate = path.with_suffix(ext)
                if candidate.is_file():
                    path = candidate
                    break
        self.manifest_path = path
        self.assets_path = assets_path
        self.manifest_defaults: SpriteDefaultsModel = load_sprite_manifest_defaults(manifest_path=self.manifest_path)
        self._textures_loaded = False
        self.full_sheet: arcade.Texture | None = None
        self.frame_width = 0
        self.frame_height = 0
        self.animations_config: dict[str, Any] = {}
        self._cache: dict[str, list[arcade.Texture]] = {}

    def _load_textures(self) -> None:
        """Load and parse the YAML or JSON manifest and extract textures.

        Raises:
            FileNotFoundError: If the manifest file or referenced sprite sheet image is missing.
            ValueError: If a frame definition inside the manifest is invalid.
        """
        if self._textures_loaded:
            return

        try:
            raw_data = load_data_file(path=self.manifest_path)
            manifest = SpriteManifestModel.model_validate(raw_data)

            # Resolve image path relative to the manifest file's directory first, then assets_path
            image_rel_path = manifest.image
            image_path = self.manifest_path.parent / image_rel_path
            if not image_path.exists() and self.assets_path is not None:
                fallback_image = self.assets_path / image_rel_path
                if fallback_image.exists():
                    image_path = fallback_image

            if not image_path.exists():
                raise FileNotFoundError(f"Sprite sheet image not found at: {image_path}")

            self.frame_width = manifest.frame_size.width
            self.frame_height = manifest.frame_size.height
            self.animations_config = {k: v.model_dump() for k, v in manifest.animations.items()}

            self.full_sheet = arcade.load_texture(image_path)
            width = self.full_sheet.width

            cols = width // self.frame_width

            # Extract frames for each animation key
            for anim_name, config in self.animations_config.items():
                frames_def = config.get("frames", [])
                frames = []
                for frame_def in frames_def:
                    if isinstance(frame_def, int):
                        col = frame_def % cols
                        row = frame_def // cols
                    elif isinstance(frame_def, (list, tuple)) and len(frame_def) == 2:
                        col, row = frame_def
                    else:
                        raise ValueError(f"Invalid frame definition in {anim_name}: {frame_def}")

                    x = col * self.frame_width
                    y = row * self.frame_height
                    tex = self.full_sheet.crop(x, y, self.frame_width, self.frame_height)
                    frames.append(tex)

                self._cache[anim_name] = frames

            self._textures_loaded = True
            logger.info("ManifestSpriteSheet: Successfully loaded sprite manifest from %s", self.manifest_path)
        except Exception:
            logger.exception("Failed to load manifest sprite sheet: %s", self.manifest_path)
            raise

    def get_animation_textures(
        self, *, action: AnimationAction | str, direction: Direction | None = None
    ) -> list[arcade.Texture]:
        """Retrieve the list of textures for a specific action and direction.

        Args:
            action: The AnimationAction enum value or string action name.
            direction: Optional Direction enum value.

        Returns:
            List of arcade.Texture frames for the requested animation sequence.

        Raises:
            ActionNotAvailableError: If the requested action is not supported.
        """
        self._load_textures()

        action_str = action.value if isinstance(action, AnimationAction) else str(action)

        # Check candidate keys in order
        candidates = []
        if direction:
            candidates.append(f"{action_str}_{direction.value}")
        candidates.append(action_str)

        # Fallbacks for WAIT action
        if action == AnimationAction.WAIT or action_str == "wait":
            if direction:
                candidates.append(f"idle_{direction.value}")
            candidates.append("idle")
            # If wait/idle is not found, we can fall back to first frame of walk
            if direction:
                walk_key = f"walk_{direction.value}"
                if walk_key in self._cache:
                    walk_frames = self._cache[walk_key]
                    if walk_frames:
                        return [walk_frames[0]]

        # Find the first matching candidate in the cache
        for cand in candidates:
            if cand in self._cache:
                return self._cache[cand]

        raise ActionNotAvailableError(
            action=action_str,
            message=f"Sprite manifest {self.manifest_path} does not support action '{action_str}'",
        )

    def get_idle_texture(self, *, direction: Direction = Direction.SOUTH) -> arcade.Texture:
        """Retrieve the idle texture for a specific direction.

        Args:
            direction: Direction enum value. Default SOUTH.

        Returns:
            An arcade.Texture representing the idle/standing frame.

        Raises:
            ActionNotAvailableError: If the idle animation/action is not supported by this sprite.
        """
        self._load_textures()

        # Try to resolve idle from WAIT action
        try:
            wait_textures = self.get_animation_textures(action=AnimationAction.WAIT, direction=direction)
            if wait_textures:
                return wait_textures[0]
        except ActionNotAvailableError:
            pass

        # Try to resolve idle from WALK action
        try:
            walk_textures = self.get_animation_textures(action=AnimationAction.WALK, direction=direction)
            if walk_textures:
                return walk_textures[0]
        except ActionNotAvailableError:
            pass

        raise ActionNotAvailableError(
            action="idle",
            message=f"Idle texture unavailable for direction '{direction.value}' on {self.manifest_path}",
        )
