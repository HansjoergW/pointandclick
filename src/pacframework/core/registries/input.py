"""Input Action Registry and Keybinding Management.

Provides an extensible registry for keyboard shortcuts and input actions,
decoupling presentation views from hardcoded key symbols and allowing configurable key mappings.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from pacframework.core.events import (
    LoadGameRequestedEvent,
    SaveGameRequestedEvent,
    ToggleDebugModeRequestedEvent,
    ToggleFullscreenRequestedEvent,
    TogglePauseRequestedEvent,
)
from pacframework.core.registries.key_mapping import (
    MOD_ALT,
    MOD_CTRL,
    MOD_SHIFT,
    KeyBinding,
)

if TYPE_CHECKING:
    from pacframework.core.audio import AudioManager
    from pacframework.core.engine.game_config import PACGameConfig
    from pacframework.core.events.bus import EventBus
    from pacframework.core.inventory import InventoryManager
    from pacframework.core.scene.scene_manager import SceneManager

logger = logging.getLogger(__name__)


@runtime_checkable
class InputActionContext(Protocol):
    """Context protocol providing input action handlers access to gameplay subsystems."""

    @property
    def scene_manager(self) -> SceneManager:
        """Scene manager instance."""
        ...

    @property
    def inventory(self) -> InventoryManager:
        """Inventory manager instance."""
        ...

    @property
    def audio(self) -> AudioManager:
        """Audio manager instance."""
        ...

    @property
    def config(self) -> PACGameConfig:
        """Game configuration instance."""
        ...

    @property
    def event_bus(self) -> EventBus:
        """EventBus instance for publishing decoupled request events."""
        ...


InputActionHandler = Callable[..., None]


class InputActionRegistry:
    """Registry managing configurable input actions and their execution handlers."""

    def __init__(self, *, name: str = "input_action") -> None:
        """Initialize InputActionRegistry.

        Args:
            name: Registry identifier name.
        """
        self.name = name
        self._handlers: dict[str, InputActionHandler] = {}
        self._bindings: dict[str, KeyBinding] = {}

    def copy(self) -> InputActionRegistry:
        """Create an isolated shallow copy of this registry.

        Returns:
            New InputActionRegistry with copied handlers and bindings.
        """
        cloned = InputActionRegistry(name=f"{self.name}_copy")
        cloned._handlers = dict(self._handlers)
        cloned._bindings = dict(self._bindings)
        return cloned

    def register(
        self,
        *,
        action_name: str,
        handler: InputActionHandler | None = None,
        default_binding: KeyBinding | str | None = None,
    ) -> Any:
        """Register an input action and its handler.

        Can be used directly or as a decorator.

        Args:
            action_name: The action identifier string (e.g. 'quick_save').
            handler: Optional callable handler.
            default_binding: Optional default key binding (KeyBinding or string).

        Returns:
            The handler or a decorator callable.
        """
        norm_name = action_name.lower().strip()

        if default_binding is not None:
            binding_obj = (
                KeyBinding.from_str(value=default_binding) if isinstance(default_binding, str) else default_binding
            )
            self._bindings[norm_name] = binding_obj

        def decorator(*, target: InputActionHandler) -> InputActionHandler:
            self._handlers[norm_name] = target
            logger.debug("Registered input action '%s' in registry '%s'", norm_name, self.name)
            return target

        if handler is not None:
            self._handlers[norm_name] = handler
            logger.debug("Registered input action '%s' in registry '%s'", norm_name, self.name)
            return handler

        return lambda target: decorator(target=target)

    def bind_key(self, *, action_name: str, binding: KeyBinding | str) -> None:
        """Assign or rebind a physical key combination to a logical action.

        Args:
            action_name: Action identifier string.
            binding: KeyBinding instance or string (e.g., 'F5', 'CTRL+S').
        """
        norm_name = action_name.lower().strip()
        binding_obj = KeyBinding.from_str(value=binding) if isinstance(binding, str) else binding
        self._bindings[norm_name] = binding_obj
        logger.debug("Bound action '%s' to %s in registry '%s'", norm_name, binding_obj, self.name)

    def get_binding(self, *, action_name: str) -> KeyBinding | None:
        """Retrieve the configured keybinding for an action.

        Args:
            action_name: Action identifier string.

        Returns:
            The KeyBinding instance or None if unbound.
        """
        return self._bindings.get(action_name.lower().strip())

    def apply_config(self, *, keybindings: dict[str, str]) -> None:
        """Apply a batch of keybindings from configuration.

        Args:
            keybindings: Mapping from action_name to key binding string.
        """
        for action_name, binding_str in keybindings.items():
            self.bind_key(action_name=action_name, binding=binding_str)

    def has(self, *, action_name: str) -> bool:
        """Check if an action handler is registered.

        Args:
            action_name: Action identifier string.

        Returns:
            True if registered, False otherwise.
        """
        return action_name.lower().strip() in self._handlers

    def dispatch(self, *, action_name: str, context: InputActionContext) -> bool:
        """Dispatch a registered action by name with the given context.

        Args:
            action_name: Action identifier string.
            context: The execution context (e.g. GameplayView).

        Returns:
            True if a handler was found and executed, False otherwise.
        """
        norm_name = action_name.lower().strip()
        handler = self._handlers.get(norm_name)
        if handler is None:
            logger.warning("No handler registered for input action '%s'", action_name)
            return False

        logger.info("Executing input action: %s", norm_name)
        try:
            handler(action_name=norm_name, context=context)
        except TypeError:
            handler(context=context)
        return True

    def handle_key_press(self, *, symbol: int, modifiers: int, context: InputActionContext) -> bool:
        """Match key press against registered bindings and execute the corresponding action handler.

        Args:
            symbol: Pressed key symbol.
            modifiers: Active modifier bitmask.
            context: The execution context (e.g. GameplayView).

        Returns:
            True if a matching binding was found and executed, False otherwise.
        """
        # Normalize modifiers to only consider relevant control/shift/alt bits
        normalized_mods = 0
        if modifiers & 2 != 0:  # arcade.key.MOD_CTRL / pyglet MOD_CTRL
            normalized_mods |= MOD_CTRL
        if modifiers & 1 != 0:  # arcade.key.MOD_SHIFT / pyglet MOD_SHIFT
            normalized_mods |= MOD_SHIFT
        if modifiers & 4 != 0:  # arcade.key.MOD_ALT / pyglet MOD_ALT
            normalized_mods |= MOD_ALT

        for action_name, binding in self._bindings.items():
            if binding.symbol == symbol and (
                binding.modifiers == normalized_mods or (binding.modifiers == 0 and normalized_mods == 0)
            ):
                return self.dispatch(action_name=action_name, context=context)

        return False


# Global registry singleton
input_action_registry = InputActionRegistry(name="input_action")


def register_input_action(
    *,
    action_name: str,
    handler: InputActionHandler | None = None,
    default_binding: KeyBinding | str | None = None,
) -> Any:
    """Helper function / decorator to register an input action in the global registry.

    Args:
        action_name: The action identifier string.
        handler: Optional callable handler.
        default_binding: Optional default key binding (KeyBinding or string).

    Returns:
        The handler or a decorator callable.
    """
    return input_action_registry.register(
        action_name=action_name,
        handler=handler,
        default_binding=default_binding,
    )


# ---------------------------------------------------------------------------
# Default Built-In Input Action Handlers
# ---------------------------------------------------------------------------


@register_input_action(action_name="quick_save", default_binding="F5")
def handle_quick_save(*, action_name: str, context: InputActionContext) -> None:
    """Quick-save game state to slot 'quicksave'.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    context.event_bus.publish(event=SaveGameRequestedEvent(slot_id="quicksave"))


@register_input_action(action_name="quick_load", default_binding="F9")
def handle_quick_load(*, action_name: str, context: InputActionContext) -> None:
    """Quick-load game state from slot 'quicksave'.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    context.event_bus.publish(event=LoadGameRequestedEvent(slot_id="quicksave"))


@register_input_action(action_name="toggle_debug", default_binding="F3")
def handle_toggle_debug(*, action_name: str, context: InputActionContext) -> None:
    """Toggle scene debug mode overlay.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    context.event_bus.publish(event=ToggleDebugModeRequestedEvent())


@register_input_action(action_name="toggle_fullscreen", default_binding="F11")
def handle_toggle_fullscreen(*, action_name: str, context: InputActionContext) -> None:
    """Toggle fullscreen mode.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    context.event_bus.publish(event=ToggleFullscreenRequestedEvent())


@register_input_action(action_name="toggle_pause", default_binding="P")
def handle_toggle_pause(*, action_name: str, context: InputActionContext) -> None:
    """Toggle gameplay pause mode.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    context.event_bus.publish(event=TogglePauseRequestedEvent())


__all__ = [
    "MOD_ALT",
    "MOD_CTRL",
    "MOD_SHIFT",
    "InputActionContext",
    "InputActionHandler",
    "InputActionRegistry",
    "KeyBinding",
    "handle_quick_load",
    "handle_quick_save",
    "handle_toggle_debug",
    "handle_toggle_fullscreen",
    "handle_toggle_pause",
    "input_action_registry",
    "register_input_action",
]
