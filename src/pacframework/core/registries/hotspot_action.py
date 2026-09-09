"""Hotspot Action Registry and Handlers.

Provides an extensible registry for actions triggered by clicking hotspots
(e.g., 'cutscene:intro', 'ink:dialogue_knot', 'change_scene:room_tavern',
'audio:play_sound:...', or default fallback dialogue).
"""

import logging
from collections.abc import Callable
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


@runtime_checkable
class HotspotActionContext(Protocol):
    """Context protocol providing handlers access to gameplay subsystems."""

    @property
    def scene_manager(self) -> Any:
        """Scene manager instance."""
        ...

    @property
    def cutscene_runner(self) -> Any:
        """Cutscene runner instance."""
        ...

    @property
    def dialog_ui(self) -> Any:
        """Dialog UI section instance."""
        ...

    @property
    def audio(self) -> Any:
        """Audio manager instance."""
        ...

    @property
    def config(self) -> Any:
        """Game configuration instance."""
        ...

    def change_scene(self, *, target_scene: str) -> None:
        """Switch current scene.

        Args:
            target_scene: Identifier of target scene to load.
        """
        ...

    def trigger_dialog_or_knot(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger Ink dialogue knot or text playback.

        Args:
            dialog_payload: Ink knot or raw text.
            speaker_name: Optional speaker identifier.
        """
        ...


HotspotActionHandler = Callable[..., None]


class HotspotActionRegistry:
    """Registry managing prefix-based action handlers triggered from scene hotspots."""

    def __init__(self, *, name: str = "hotspot_action") -> None:
        """Initialize the HotspotActionRegistry.

        Args:
            name: Registry identifier name.
        """
        self.name = name
        self._handlers: dict[str, HotspotActionHandler] = {}
        self._default_handler: HotspotActionHandler | None = None

    def register(
        self,
        *,
        prefix: str,
        handler: HotspotActionHandler | None = None,
    ) -> Any:
        """Register an action handler for a specific prefix string.

        Can be used directly or as a decorator.

        Args:
            prefix: The prefix string (e.g. 'cutscene:', 'ink:', 'change_scene:').
            handler: Optional callable handler.

        Returns:
            The handler or a decorator callable.
        """
        norm_prefix = prefix.strip()

        def decorator(*, target: HotspotActionHandler) -> HotspotActionHandler:
            self._handlers[norm_prefix] = target
            logger.debug("Registered hotspot action prefix '%s' in registry '%s'", norm_prefix, self.name)
            return target

        if handler is not None:
            self._handlers[norm_prefix] = handler
            logger.debug("Registered hotspot action prefix '%s' in registry '%s'", norm_prefix, self.name)
            return handler

        return lambda target: decorator(target=target)

    def set_default_handler(self, *, handler: HotspotActionHandler) -> None:
        """Set fallback handler used when no prefix matches.

        Args:
            handler: The fallback callable handler.
        """
        self._default_handler = handler

    def has(self, *, prefix: str) -> bool:
        """Check if an action handler is registered for the prefix.

        Args:
            prefix: Prefix identifier string.

        Returns:
            True if registered, False otherwise.
        """
        return prefix.strip() in self._handlers

    def get(self, *, prefix: str) -> HotspotActionHandler | None:
        """Get the action handler for the given prefix.

        Args:
            prefix: Prefix identifier string.

        Returns:
            The registered handler callable or None.
        """
        return self._handlers.get(prefix.strip())

    def list_prefixes(self) -> list[str]:
        """List all registered prefix strings.

        Returns:
            List of registered prefix strings.
        """
        return list(self._handlers.keys())

    def dispatch(
        self,
        *,
        action_payload: str,
        context: Any,
        speaker_name: str | None = None,
    ) -> bool:
        """Dispatch a hotspot action payload to the matching prefix handler or default fallback.

        Args:
            action_payload: The raw action payload string.
            context: The execution context (e.g. GameplayView).
            speaker_name: Optional speaker name from the hotspot.

        Returns:
            True if an action was executed, False otherwise.
        """
        clean_payload = action_payload.strip()

        # Sort prefixes by descending length so more specific prefixes match first
        for prefix in sorted(self._handlers.keys(), key=len, reverse=True):
            if clean_payload.startswith(prefix):
                handler = self._handlers[prefix]
                action_arg = clean_payload[len(prefix) :].strip()
                logger.info("Dispatching hotspot action prefix '%s' with arg '%s'", prefix, action_arg)
                try:
                    handler(
                        action_arg=action_arg,
                        full_payload=clean_payload,
                        context=context,
                        speaker_name=speaker_name,
                    )
                except TypeError:
                    handler(action_arg=action_arg, context=context)
                return True

        if self._default_handler is not None:
            logger.info("Dispatching hotspot action to default fallback handler: %s", clean_payload)
            try:
                self._default_handler(
                    full_payload=clean_payload,
                    action_arg=clean_payload,
                    context=context,
                    speaker_name=speaker_name,
                )
            except TypeError:
                self._default_handler(action_arg=clean_payload, context=context)
            return True

        logger.warning("No handler or default fallback registered for hotspot payload '%s'", clean_payload)
        return False


# Global registry singleton
hotspot_action_registry = HotspotActionRegistry(name="hotspot_action")


def register_hotspot_action(
    *,
    prefix: str,
    handler: HotspotActionHandler | None = None,
) -> Any:
    """Register a hotspot action handler in the global hotspot_action_registry.

    Args:
        prefix: Unique prefix string identifier (e.g. 'cutscene:').
        handler: Optional handler callable.

    Returns:
        The registered handler or decorator.
    """
    return hotspot_action_registry.register(prefix=prefix, handler=handler)


# -----------------------------------------------------------------------------
# Standard Built-In Handlers
# -----------------------------------------------------------------------------


@register_hotspot_action(prefix="cutscene:")
def _handle_cutscene(*, action_arg: str, context: Any, **kwargs: Any) -> None:
    cutscene_id = action_arg
    scene = context.scene_manager.current_scene if hasattr(context, "scene_manager") else None
    if scene and cutscene_id in scene.cutscenes:
        context.cutscene_runner.start_cutscene(cutscene_id=cutscene_id, steps=scene.cutscenes[cutscene_id])
    else:
        logger.warning("Cutscene '%s' referenced by hotspot not found.", cutscene_id)


@register_hotspot_action(prefix="ink:")
def _handle_ink(*, full_payload: str, context: Any, speaker_name: str | None = None, **kwargs: Any) -> None:
    context.trigger_dialog_or_knot(dialog_payload=full_payload, speaker_name=speaker_name)


@register_hotspot_action(prefix="change_scene:")
def _handle_change_scene(*, action_arg: str, context: Any, **kwargs: Any) -> None:
    if hasattr(context, "scene_coordinator") and context.scene_coordinator:
        context.scene_coordinator.change_scene(target_scene=action_arg)
    elif hasattr(context, "change_scene"):
        context.change_scene(target_scene=action_arg)


@register_hotspot_action(prefix="audio:")
def _handle_audio(*, action_arg: str, context: Any, **kwargs: Any) -> None:
    # audio_sub can be 'play_sound:path', 'play_music:path', 'stop_music', 'play_ui:path'
    if not (hasattr(context, "audio") and context.audio):
        return

    assets_dir = context.config.assets_dir if hasattr(context, "config") and context.config else None

    if action_arg.startswith("play_sound:"):
        rel_path = action_arg[11:].strip()
        s_path = assets_dir / rel_path if assets_dir else rel_path
        context.audio.play_sfx(file_path=s_path)
    elif action_arg.startswith("play_music:"):
        rel_path = action_arg[11:].strip()
        m_path = assets_dir / rel_path if assets_dir else rel_path
        context.audio.play_music(file_path=m_path, loop=True, crossfade_sec=1.0)
    elif action_arg == "stop_music":
        context.audio.stop_music(fade_out_sec=1.0)
    elif action_arg.startswith("play_ui:"):
        rel_path = action_arg[8:].strip()
        u_path = assets_dir / rel_path if assets_dir else rel_path
        context.audio.play_ui(file_path=u_path)


def _default_dialog_fallback(
    *,
    full_payload: str,
    context: Any,
    speaker_name: str | None = None,
    **kwargs: Any,
) -> None:
    context.dialog_ui.show_dialog(text=full_payload, speaker=speaker_name)


# Set the default fallback handler on global registry
hotspot_action_registry.set_default_handler(handler=_default_dialog_fallback)
