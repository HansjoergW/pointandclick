"""Ink Narrative Event Registry and Handlers.

Provides an extensible registry for narrative events triggered from Ink story scripts
(e.g., '# EVENT: ADD_ITEM(key)' or direct tags like '# play_sound: click.ogg').
"""

import contextlib
import logging
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

if TYPE_CHECKING:
    from pacframework.core.audio import AudioManager
    from pacframework.core.engine.game_config import PACGameConfig
    from pacframework.core.inventory import InventoryManager
    from pacframework.core.narrative.ink_runner import InkRunner
    from pacframework.core.navigation.geometry import CameraControllerProtocol, Point
    from pacframework.core.scene.entities import PlayerCharacterEntity
    from pacframework.core.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)


@runtime_checkable
class InkEventContext(Protocol):
    """Context protocol providing handlers access to gameplay subsystems."""

    @property
    def inventory(self) -> InventoryManager:
        """Inventory manager."""
        ...

    @property
    def ink_runner(self) -> InkRunner:
        """Ink narrative runner."""
        ...

    @property
    def scene_manager(self) -> SceneManager:
        """Scene manager."""
        ...

    @property
    def camera_controller(self) -> CameraControllerProtocol:
        """Camera controller."""
        ...

    @property
    def audio(self) -> AudioManager | None:
        """Optional audio manager."""
        ...

    @property
    def player(self) -> PlayerCharacterEntity:
        """Player character entity."""
        ...

    @property
    def config(self) -> PACGameConfig:
        """Game configuration instance."""
        ...

    def change_scene(self, *, target_scene: str, player_pos: Point | None = None) -> None:
        """Switch scene and position player.

        Args:
            target_scene: Identifier of target scene to load.
            player_pos: Optional override position for the player.
        """
        ...

    def _resolve_audio_path(self, *, path_str: str) -> Path:
        """Resolve audio file path against assets directory.

        Args:
            path_str: Relative or absolute audio file path string.

        Returns:
            The resolved Path or audio reference.
        """
        ...


InkEventHandler = Callable[..., None]


class InkEventRegistry:
    """Registry managing narrative event handlers triggered from Ink scripts."""

    def __init__(self, *, name: str = "ink_event") -> None:
        """Initialize the InkEventRegistry.

        Args:
            name: Registry identifier name.
        """
        self.name = name
        self._handlers: dict[str, InkEventHandler] = {}

    def register(
        self,
        *,
        event_name: str,
        handler: InkEventHandler | None = None,
    ) -> Any:
        """Register an event handler for a specific event name.

        Can be used directly or as a decorator.

        Args:
            event_name: The event identifier string (e.g. 'ADD_ITEM', 'PLAY_SOUND').
            handler: Optional callable handler.

        Returns:
            The handler or a decorator callable.
        """
        norm_name = event_name.upper().strip()

        def decorator(*, target: InkEventHandler) -> InkEventHandler:
            self._handlers[norm_name] = target
            logger.debug("Registered Ink event '%s' in registry '%s'", norm_name, self.name)
            return target

        if handler is not None:
            self._handlers[norm_name] = handler
            logger.debug("Registered Ink event '%s' in registry '%s'", norm_name, self.name)
            return handler

        return lambda target: decorator(target=target)

    def has(self, *, event_name: str) -> bool:
        """Check if an event handler is registered for the event name.

        Args:
            event_name: Event identifier string.

        Returns:
            True if registered, False otherwise.
        """
        return event_name.upper().strip() in self._handlers

    def get(self, *, event_name: str) -> InkEventHandler | None:
        """Get the event handler for the given event name.

        Args:
            event_name: Event identifier string.

        Returns:
            The registered handler callable or None.
        """
        return self._handlers.get(event_name.upper().strip())

    def dispatch(self, *, event_name: str, event_arg: str, context: InkEventContext) -> bool:
        """Dispatch an Ink event to its registered handler.

        Args:
            event_name: Event identifier string.
            event_arg: Parameter string extracted from the event tag.
            context: The execution context satisfying InkEventContext.

        Returns:
            True if a handler was found and executed, False otherwise.
        """
        norm_name = event_name.upper().strip()
        handler = self._handlers.get(norm_name)
        if handler is None:
            logger.warning("No handler registered for Ink event '%s'(%s)", event_name, event_arg)
            return False

        logger.info("Dispatching Ink event: %s(%s)", norm_name, event_arg)
        try:
            handler(event_name=norm_name, event_arg=event_arg, context=context)
        except TypeError:
            # Fallback if handler expects positional keyword or context-only signature
            handler(event_arg=event_arg, context=context)
        return True


# Global registry singleton
ink_event_registry = InkEventRegistry(name="ink_event")


def register_ink_event(
    *,
    event_name: str,
    handler: InkEventHandler | None = None,
) -> Any:
    """Register an Ink narrative event handler in the global ink_event_registry.

    Args:
        event_name: Unique event string identifier.
        handler: Optional handler callable.

    Returns:
        The registered handler or decorator.
    """
    return ink_event_registry.register(event_name=event_name, handler=handler)


# -----------------------------------------------------------------------------
# Standard Built-In Handlers
# -----------------------------------------------------------------------------


@register_ink_event(event_name="ADD_ITEM")
def _handle_add_item(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    context.inventory.add_item(item_id=event_arg)
    with contextlib.suppress(Exception):
        context.ink_runner.set_variable(var_name=f"has_{event_arg}", value=True)


@register_ink_event(event_name="CHANGE_SCENE")
def _handle_change_scene(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    context.change_scene(target_scene=event_arg)


@register_ink_event(event_name="CAMERA_ZOOM")
def _handle_camera_zoom(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    parts = [p.strip() for p in event_arg.split(",")]
    zoom_val = float(parts[0]) if parts and parts[0] else 1.5
    dur_val = float(parts[1]) if len(parts) > 1 and parts[1] else 1.0
    if len(parts) > 2 and parts[2]:
        ent = context.scene_manager.get_entity(entity_id=parts[2])
        if ent:
            context.camera_controller.set_target(target=ent)
    context.camera_controller.zoom_to(target_zoom=zoom_val, duration=dur_val)


@register_ink_event(event_name="CAMERA_RESET")
def _handle_camera_reset(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    dur_val = float(event_arg.strip()) if event_arg and event_arg.strip() else 0.8
    context.camera_controller.set_target(target=context.player)
    context.camera_controller.reset_zoom(duration=dur_val)


def _resolve_audio(*, path_str: str, context: InkEventContext) -> Path:
    arg_clean = path_str.strip()
    return context._resolve_audio_path(path_str=arg_clean)


@register_ink_event(event_name="PLAY_SOUND")
@register_ink_event(event_name="PLAY_SFX")
def _handle_play_sfx(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        resolved = _resolve_audio(path_str=event_arg, context=context)
        context.audio.play_sfx(file_path=resolved)


@register_ink_event(event_name="PLAY_MUSIC")
def _handle_play_music(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        resolved = _resolve_audio(path_str=event_arg, context=context)
        context.audio.play_music(file_path=resolved, loop=True, crossfade_sec=1.0)


@register_ink_event(event_name="STOP_MUSIC")
def _handle_stop_music(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        context.audio.stop_music(fade_out_sec=1.0)


@register_ink_event(event_name="PLAY_UI")
def _handle_play_ui(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        resolved = _resolve_audio(path_str=event_arg, context=context)
        context.audio.play_ui(file_path=resolved)


@register_ink_event(event_name="PLAY_JINGLE")
def _handle_play_jingle(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        arg_clean = event_arg.strip()
        # Allow passing config sound keys or explicit paths
        sound_path: str = arg_clean
        if context.config and context.config.audio:
            if arg_clean in ("puzzle_solved", "victory") and context.config.audio.puzzle_solved_sound:
                sound_path = context.config.audio.puzzle_solved_sound
            elif arg_clean in ("cannot_do", "failure", "failed") and context.config.audio.action_failed_sound:
                sound_path = context.config.audio.action_failed_sound

        resolved = _resolve_audio(path_str=sound_path, context=context)
        context.audio.play_sfx(file_path=resolved)
        # Duck background music slightly for 2.0s during the jingle
        context.audio.trigger_ducking(multiplier=0.4, duration_sec=2.0)


@register_ink_event(event_name="PLAY_AMBIENCE")
def _handle_play_ambience(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        resolved = _resolve_audio(path_str=event_arg, context=context)
        context.audio.play_ambience(file_path=resolved, loop=True, fade_in_sec=1.0)


@register_ink_event(event_name="STOP_AMBIENCE")
def _handle_stop_ambience(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        context.audio.stop_ambience(fade_out_sec=1.0)


@register_ink_event(event_name="START_EMITTER")
def _handle_start_emitter(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        emitter_id = event_arg.strip()
        emitter = context.audio.get_emitter(emitter_id=emitter_id)
        if emitter:
            emitter.play()


@register_ink_event(event_name="STOP_EMITTER")
def _handle_stop_emitter(*, event_arg: str, context: InkEventContext, **kwargs: Any) -> None:
    if context.audio:
        emitter_id = event_arg.strip()
        emitter = context.audio.get_emitter(emitter_id=emitter_id)
        if emitter:
            emitter.stop()
