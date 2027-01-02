"""Commands for mutating scene-level environment, audio, player, and entrances properties."""

from typing import TYPE_CHECKING, override

from pacdesigner.commands.base_command import BaseCommand
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import PerspectiveScalingModel, SceneAudioConfig

if TYPE_CHECKING:
    from pacdesigner.state.document_context import DocumentContext


class UpdateEnvironmentPropertyCommand(BaseCommand):
    """Reversible command updating scene background, foreground, or audio configuration."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        background_image: str | None = None,
        foreground_image: str | None = None,
        audio_config: SceneAudioConfig | None = None,
        text: str = "Update Scene Environment",
    ) -> None:
        """Initialize UpdateEnvironmentPropertyCommand.

        Args:
            context: Reference to DocumentContext.
            background_image: New relative background image path (or None to leave unchanged).
            foreground_image: New relative foreground image path (or None to leave unchanged).
            audio_config: New SceneAudioConfig (or None to leave unchanged).
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._new_bg: str | None = background_image
        self._new_fg: str | None = foreground_image
        self._new_audio: SceneAudioConfig | None = audio_config

        scenery = context.scene.scenery
        self._old_bg: str | None = scenery.background_image
        self._old_fg: str | None = scenery.foreground_image
        self._old_audio: SceneAudioConfig | None = (
            context.scene.audio.model_copy(deep=True) if context.scene.audio else None
        )

    @override
    def redo(self) -> None:
        """Apply modified environment properties to scenery and audio model."""
        self._apply(bg=self._new_bg, fg=self._new_fg, audio=self._new_audio)

    @override
    def undo(self) -> None:
        """Revert scenery and audio properties back to previous snapshot state."""
        self._apply_undo(bg=self._old_bg, fg=self._old_fg, audio=self._old_audio)

    def _apply(self, *, bg: str | None, fg: str | None, audio: SceneAudioConfig | None) -> None:
        """Apply attributes to scene model and notify listeners."""
        if bg is not None:
            self._context.scene.scenery.background_image = bg
        if fg is not None:
            self._context.scene.scenery.foreground_image = fg
        if audio is not None:
            self._context.scene.audio = audio
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()

    def _apply_undo(self, *, bg: str | None, fg: str | None, audio: SceneAudioConfig | None) -> None:
        """Revert attributes to scene model unconditionally."""
        self._context.scene.scenery.background_image = bg
        self._context.scene.scenery.foreground_image = fg
        self._context.scene.audio = audio
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class UpdatePlayerPropertyCommand(BaseCommand):
    """Reversible command updating player start point, initial action, offsets, or perspective scaling."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        start_point: PixelPoint | None = None,
        initial_action: str | None = None,
        perspective_scaling: PerspectiveScalingModel | None = None,
        clear_perspective_scaling: bool = False,
        is_inheriting_perspective: bool | None = None,
        draw_shadow: bool | None = None,
        clear_draw_shadow: bool = False,
        anchor_offset_y: int | None = None,
        clear_anchor_offset_y: bool = False,
        elevation: int | None = None,
        clear_elevation: bool = False,
        old_anchor_offset_y: int | None = None,
        has_old_anchor_offset_y: bool = False,
        old_elevation: int | None = None,
        has_old_elevation: bool = False,
        text: str = "Update Player Properties",
    ) -> None:
        """Initialize UpdatePlayerPropertyCommand.

        Args:
            context: Reference to DocumentContext.
            start_point: New spawn point (or None to leave unchanged).
            initial_action: New initial state (or None to leave unchanged).
            perspective_scaling: New PerspectiveScalingModel (or None to leave unchanged).
            clear_perspective_scaling: When True, removes perspective scaling from player.
            is_inheriting_perspective: Optional new scene perspective inheritance flag.
            draw_shadow: Optional new drop-shadow rendering override.
            clear_draw_shadow: When True, clears draw_shadow override back to None (inherit).
            anchor_offset_y: Optional new vertical anchor offset override in pixels.
            clear_anchor_offset_y: When True, clears anchor_offset_y override back to None (inherit).
            elevation: Optional new hover elevation override in virtual pixels.
            clear_elevation: When True, clears elevation override back to None (inherit).
            old_anchor_offset_y: Optional explicit baseline anchor_offset_y for two-tier preview commits.
            has_old_anchor_offset_y: When True, uses ``old_anchor_offset_y`` even when it is ``None``.
            old_elevation: Optional explicit baseline elevation for two-tier preview commits.
            has_old_elevation: When True, uses ``old_elevation`` even when it is ``None``.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._new_start: PixelPoint | None = start_point
        self._update_start: bool = start_point is not None
        self._new_action: str | None = initial_action
        self._new_scaling: PerspectiveScalingModel | None = (
            perspective_scaling.model_copy(deep=True) if perspective_scaling is not None else None
        )
        self._clear_scaling: bool = clear_perspective_scaling
        self._update_scaling: bool = perspective_scaling is not None or clear_perspective_scaling
        self._new_inherit: bool | None = is_inheriting_perspective

        self._new_draw_shadow: bool | None = draw_shadow
        self._clear_draw_shadow: bool = clear_draw_shadow
        self._update_draw_shadow: bool = draw_shadow is not None or clear_draw_shadow

        self._new_anchor_offset_y: int | None = anchor_offset_y
        self._clear_anchor_offset_y: bool = clear_anchor_offset_y
        self._update_anchor_offset_y: bool = anchor_offset_y is not None or clear_anchor_offset_y

        self._new_elevation: int | None = elevation
        self._clear_elevation: bool = clear_elevation
        self._update_elevation: bool = elevation is not None or clear_elevation

        player = context.scene.player
        self._old_start: PixelPoint | None = player.start_point
        self._old_action: str | None = player.initial_action
        self._old_scaling: PerspectiveScalingModel | None = (
            player.perspective_scaling.model_copy(deep=True) if player.perspective_scaling else None
        )
        self._old_inherit: bool = player.is_inheriting_perspective
        self._old_draw_shadow: bool | None = player.draw_shadow
        self._old_anchor_offset_y: int | None = (
            old_anchor_offset_y
            if (has_old_anchor_offset_y or old_anchor_offset_y is not None)
            else player.anchor_offset_y
        )
        self._old_elevation: int | None = (
            old_elevation if (has_old_elevation or old_elevation is not None) else player.elevation
        )

    @override
    def redo(self) -> None:
        """Apply player property modifications."""
        target_scaling = None if self._clear_scaling else self._new_scaling
        target_shadow = None if self._clear_draw_shadow else self._new_draw_shadow
        target_anchor = None if self._clear_anchor_offset_y else self._new_anchor_offset_y
        target_elevation = None if self._clear_elevation else self._new_elevation
        self._apply(
            start=self._new_start,
            action=self._new_action,
            scaling=target_scaling,
            is_inheriting_perspective=self._new_inherit,
            draw_shadow=target_shadow,
            anchor_offset_y=target_anchor,
            elevation=target_elevation,
        )

    @override
    def undo(self) -> None:
        """Revert player property modifications."""
        self._apply(
            start=self._old_start,
            action=self._old_action,
            scaling=self._old_scaling,
            is_inheriting_perspective=self._old_inherit if self._new_inherit is not None else None,
            draw_shadow=self._old_draw_shadow,
            anchor_offset_y=self._old_anchor_offset_y,
            elevation=self._old_elevation,
        )

    def _apply(
        self,
        *,
        start: PixelPoint | None,
        action: str | None,
        scaling: PerspectiveScalingModel | None,
        is_inheriting_perspective: bool | None = None,
        draw_shadow: bool | None = None,
        anchor_offset_y: int | None = None,
        elevation: int | None = None,
    ) -> None:
        """Apply attributes to player submodel."""
        if self._update_start:
            self._context.scene.player.start_point = start.model_copy(deep=True) if start is not None else None
        if action is not None:
            self._context.scene.player.initial_action = action
        if self._update_scaling:
            self._context.scene.player.perspective_scaling = scaling.model_copy(deep=True) if scaling else None
        if is_inheriting_perspective is not None:
            self._context.scene.player.is_inheriting_perspective = is_inheriting_perspective
        if self._update_draw_shadow:
            self._context.scene.player.draw_shadow = draw_shadow
        if self._update_anchor_offset_y:
            self._context.scene.player.anchor_offset_y = anchor_offset_y
        if self._update_elevation:
            self._context.scene.player.elevation = elevation
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class SetEntranceCommand(BaseCommand):
    """Reversible command setting or adding a scene transition entrance."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        entrance_id: str,
        entrance: EntranceModel,
        text: str = "Set Scene Entrance",
    ) -> None:
        """Initialize SetEntranceCommand.

        Args:
            context: Reference to DocumentContext.
            entrance_id: Unique entrance identifier.
            entrance: EntranceModel configuration.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._entrance_id: str = entrance_id
        self._new_entrance: EntranceModel = entrance

        entrances = context.scene.player.entrances or {}
        existing = entrances.get(entrance_id)
        self._old_entrance: EntranceModel | None = existing.model_copy(deep=True) if existing else None

    @override
    def redo(self) -> None:
        """Add or update entrance."""
        if self._context.scene.player.entrances is None:
            self._context.scene.player.entrances = {}
        self._context.scene.player.entrances[self._entrance_id] = self._new_entrance
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()

    @override
    def undo(self) -> None:
        """Revert entrance changes by restoring previous entrance configuration or deleting it."""
        if self._context.scene.player.entrances is None:
            return
        if self._old_entrance is not None:
            self._context.scene.player.entrances[self._entrance_id] = self._old_entrance
        else:
            self._context.scene.player.entrances.pop(self._entrance_id, None)
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class RemoveEntranceCommand(BaseCommand):
    """Reversible command removing an entrance from scene."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        entrance_id: str,
        text: str = "Remove Scene Entrance",
    ) -> None:
        """Initialize RemoveEntranceCommand.

        Args:
            context: Reference to DocumentContext.
            entrance_id: Unique entrance identifier to remove.
            text: Command description text.
        """
        super().__init__(context=context, text=text)
        self._entrance_id: str = entrance_id
        entrances = context.scene.player.entrances or {}
        existing = entrances.get(entrance_id)
        self._saved_entrance: EntranceModel | None = existing.model_copy(deep=True) if existing else None

    @override
    def redo(self) -> None:
        """Remove specified entrance identifier from scene player entrances map."""
        if self._context.scene.player.entrances is not None:
            self._context.scene.player.entrances.pop(self._entrance_id, None)
            self._context._set_dirty(is_dirty=True)
            self._context.player_changed.emit()

    @override
    def undo(self) -> None:
        """Restore previously removed entrance definition to scene player entrances map."""
        if self._saved_entrance is not None:
            if self._context.scene.player.entrances is None:
                self._context.scene.player.entrances = {}
            self._context.scene.player.entrances[self._entrance_id] = self._saved_entrance
            self._context._set_dirty(is_dirty=True)
            self._context.player_changed.emit()


class UpdateWorldBoundsCommand(BaseCommand):
    """Update scene.scenery.world_bounds (width and height, or None to clear) with undo/redo."""

    def __init__(
        self,
        *,
        context: DocumentContext,
        width: int | None,
        height: int | None,
        text: str = "Update World Bounds",
    ) -> None:
        """Initialize UpdateWorldBoundsCommand.

        Args:
            context: Reference to DocumentContext.
            width: New world bounds width in virtual pixels, or None to reset world_bounds to None.
            height: New world bounds height in virtual pixels, or None to reset world_bounds to None.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        from pacframework.core.scene.models import WorldBoundsModel

        current = context.scene.scenery.world_bounds
        self._old_bounds: WorldBoundsModel | None = current.model_copy(deep=True) if current is not None else None
        self._new_bounds: WorldBoundsModel | None = (
            WorldBoundsModel(width=width, height=height) if width is not None and height is not None else None
        )

    @override
    def redo(self) -> None:
        """Apply new world bounds (or reset to None)."""
        self._context.scene.scenery.world_bounds = (
            self._new_bounds.model_copy(deep=True) if self._new_bounds is not None else None
        )
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()

    @override
    def undo(self) -> None:
        """Restore previous world bounds."""
        self._context.scene.scenery.world_bounds = (
            self._old_bounds.model_copy(deep=True) if self._old_bounds is not None else None
        )
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()


class UpdateScenePerspectiveScalingCommand(BaseCommand):
    """Update scene.scenery.perspective_scaling (or reset to None) with undo/redo."""

    def __init__(
        self,
        *,
        context: "DocumentContext",
        perspective_scaling: PerspectiveScalingModel | None,
        text: str = "Update Scene Perspective Scaling",
    ) -> None:
        """Initialize UpdateScenePerspectiveScalingCommand.

        Args:
            context: Reference to DocumentContext.
            perspective_scaling: New global perspective scaling model, or None to disable.
            text: Human-readable command description.
        """
        super().__init__(context=context, text=text)
        current = context.scene.scenery.perspective_scaling
        self._old_scaling: PerspectiveScalingModel | None = (
            current.model_copy(deep=True) if current is not None else None
        )
        self._new_scaling: PerspectiveScalingModel | None = (
            perspective_scaling.model_copy(deep=True) if perspective_scaling is not None else None
        )

    @override
    def redo(self) -> None:
        """Apply new scene-level perspective scaling."""
        self._context.scene.scenery.perspective_scaling = (
            self._new_scaling.model_copy(deep=True) if self._new_scaling is not None else None
        )
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()

    @override
    def undo(self) -> None:
        """Restore previous scene-level perspective scaling."""
        self._context.scene.scenery.perspective_scaling = (
            self._old_scaling.model_copy(deep=True) if self._old_scaling is not None else None
        )
        self._context._set_dirty(is_dirty=True)
        self._context.environment_changed.emit()
