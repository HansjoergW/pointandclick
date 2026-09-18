"""Input Action Registry and Keybinding Management.

Provides an extensible registry for keyboard shortcuts and input actions,
decoupling presentation views from hardcoded key symbols and allowing configurable key mappings.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from pacframework.core.events import ToggleDebugModeRequestedEvent

if TYPE_CHECKING:
    from pacframework.core.events.bus import EventBus

logger = logging.getLogger(__name__)


# Standard modifier masks (engine-agnostic bitmasks matching pyglet/arcade conventions)
MOD_SHIFT: int = 1 << 0
MOD_CTRL: int = 1 << 1
MOD_ALT: int = 1 << 2


# Standard ASCII / Function key mapping dictionary (lowercase names to symbols)
_KEY_NAME_MAP: dict[str, int] = {
    # Function keys
    "f1": 65470,
    "f2": 65471,
    "f3": 65472,
    "f4": 65473,
    "f5": 65474,
    "f6": 65475,
    "f7": 65476,
    "f8": 65477,
    "f9": 65478,
    "f10": 65479,
    "f11": 65480,
    "f12": 65481,
    # Navigation & control keys
    "escape": 65307,
    "esc": 65307,
    "tab": 65289,
    "enter": 65293,
    "return": 65293,
    "space": 32,
    "backspace": 65288,
    "delete": 65535,
    "home": 65360,
    "end": 65367,
    "pageup": 65365,
    "pagedown": 65366,
    "up": 65362,
    "down": 65364,
    "left": 65361,
    "right": 65363,
}

# Fill standard ASCII letters and numbers (a-z -> ord('a'), 0-9 -> ord('0'))
for _c in "abcdefghijklmnopqrstuvwxyz0123456789":
    _KEY_NAME_MAP[_c] = ord(_c)


@dataclass(frozen=True)
class KeyBinding:
    """Represents a physical key symbol and optional modifier bitmask."""

    symbol: int
    modifiers: int = 0

    @classmethod
    def from_str(cls, *, value: str) -> KeyBinding:
        """Parse a human-readable key specification string into a KeyBinding.

        Supported formats:
        - "F5", "F9", "ESCAPE", "SPACE", "A", "1"
        - "CTRL+S", "SHIFT+F3", "CTRL+ALT+D"

        Args:
            value: Human-readable key binding string.

        Returns:
            KeyBinding instance.

        Raises:
            ValueError: If the key name cannot be resolved.
        """
        raw_tokens = [tok.strip().lower() for tok in value.split("+") if tok.strip()]
        if not raw_tokens:
            raise ValueError(f"Empty key binding string: {value!r}")

        mod_mask = 0
        key_symbol: int | None = None

        for token in raw_tokens:
            if token in ("ctrl", "control"):
                mod_mask |= MOD_CTRL
            elif token == "shift":
                mod_mask |= MOD_SHIFT
            elif token in ("alt", "option"):
                mod_mask |= MOD_ALT
            else:
                if key_symbol is not None:
                    raise ValueError(f"Multiple key symbols specified in binding: {value!r}")
                if token in _KEY_NAME_MAP:
                    key_symbol = _KEY_NAME_MAP[token]
                elif len(token) == 1:
                    key_symbol = ord(token)
                else:
                    raise ValueError(f"Unknown key name {token!r} in binding: {value!r}")

        if key_symbol is None:
            raise ValueError(f"No key symbol specified in binding: {value!r}")

        return cls(symbol=key_symbol, modifiers=mod_mask)


@runtime_checkable
class InputActionContext(Protocol):
    """Context protocol providing input action handlers access to gameplay subsystems."""

    @property
    def scene_manager(self) -> Any:
        """Scene manager instance."""
        ...

    @property
    def inventory(self) -> Any:
        """Inventory manager instance."""
        ...

    @property
    def audio(self) -> Any:
        """Audio manager instance."""
        ...

    @property
    def config(self) -> Any:
        """Game configuration instance."""
        ...

    @property
    def event_bus(self) -> EventBus | None:
        """Optional EventBus for pub/sub decoupling."""
        ...

    @property
    def save_load_coordinator(self) -> Any:
        """Optional SaveLoadCoordinator instance."""
        ...

    def save_game(self, *, slot_id: str = "quicksave") -> None:
        """Save gameplay state to a slot.

        Args:
            slot_id: Unique slot ID.
        """
        ...

    def load_game(self, *, slot_id: str = "quicksave") -> None:
        """Load gameplay state from a slot.

        Args:
            slot_id: Unique slot ID.
        """
        ...

    def toggle_fullscreen(self) -> None:
        """Toggle window fullscreen mode."""
        ...

    def open_save_dialog(self) -> None:
        """Open modal save dialogue."""
        ...

    def open_load_dialog(self) -> None:
        """Open modal load dialogue."""
        ...

    def toggle_pause(self) -> None:
        """Toggle modal pause dialogue / gameplay pause."""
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

    def dispatch(self, *, action_name: str, context: Any) -> bool:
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

    def handle_key_press(self, *, symbol: int, modifiers: int, context: Any) -> bool:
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
    if hasattr(context, "save_load_coordinator") and context.save_load_coordinator:
        context.save_load_coordinator.save_game(slot_id="quicksave")
    elif hasattr(context, "save_game"):
        context.save_game(slot_id="quicksave")


@register_input_action(action_name="quick_load", default_binding="F9")
def handle_quick_load(*, action_name: str, context: InputActionContext) -> None:
    """Quick-load game state from slot 'quicksave'.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    try:
        if hasattr(context, "save_load_coordinator") and context.save_load_coordinator:
            context.save_load_coordinator.load_game(slot_id="quicksave")
        elif hasattr(context, "load_game"):
            context.load_game(slot_id="quicksave")
    except Exception as e:
        logger.warning("Failed to quickload: %s", e)


@register_input_action(action_name="toggle_debug", default_binding="F3")
def handle_toggle_debug(*, action_name: str, context: InputActionContext) -> None:
    """Toggle scene debug mode overlay.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    if hasattr(context, "event_bus") and context.event_bus:
        context.event_bus.publish(event=ToggleDebugModeRequestedEvent())
    else:
        scene_section = getattr(context, "scene_section", None)
        if scene_section:
            scene_section.debug_mode = not scene_section.debug_mode


@register_input_action(action_name="toggle_fullscreen", default_binding="F11")
def handle_toggle_fullscreen(*, action_name: str, context: InputActionContext) -> None:
    """Toggle fullscreen mode.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    if hasattr(context, "toggle_fullscreen"):
        context.toggle_fullscreen()


@register_input_action(action_name="toggle_pause", default_binding="P")
def handle_toggle_pause(*, action_name: str, context: InputActionContext) -> None:
    """Toggle gameplay pause mode.

    Args:
        action_name: Action identifier string.
        context: Execution context.
    """
    if hasattr(context, "toggle_pause"):
        context.toggle_pause()
