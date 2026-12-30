"""Protocols for presentation views and startup view factories."""

from collections.abc import Callable
from typing import TYPE_CHECKING, Protocol, runtime_checkable

import arcade

if TYPE_CHECKING:
    from pacframework.core.context import GameContext


@runtime_checkable
class MainMenuViewProtocol(Protocol):
    """Protocol for startup main menu Arcade views."""

    def setup(self) -> None:
        """Initialize menu resources and state."""
        ...

    def on_draw(self) -> None:
        """Render the main menu view."""
        ...

    def on_update(self, delta_time: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update main menu state.

        Args:
            delta_time: Time elapsed since last update in seconds.
        """
        ...

    def on_resize(self, width: int, height: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle physical window resize events.

        Args:
            width: New physical window width.
            height: New physical window height.
        """
        ...

    def on_mouse_press(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Handle mouse press input.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            button: Mouse button identifier.
            modifiers: Active keyboard modifier bitmask.
        """
        ...

    def on_mouse_motion(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, dx: int, dy: int
    ) -> None:
        """Handle mouse motion input.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            dx: Horizontal delta movement.
            dy: Vertical delta movement.
        """
        ...

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle keyboard press input.

        Args:
            symbol: Arcade key symbol.
            modifiers: Active keyboard modifier bitmask.
        """
        ...


class LoadSlotCallback(Protocol):
    """Callback protocol invoked when loading a saved game slot from the main menu."""

    def __call__(self, *, slot_id: str) -> None:
        """Load the specified save slot.

        Args:
            slot_id: Identifier of the save slot to restore.
        """
        ...


class MainMenuViewFactory(Protocol):
    """Factory protocol for constructing a custom or default main menu Arcade view."""

    def __call__(
        self,
        *,
        context: "GameContext",
        on_play: Callable[[], None],
        on_load_slot: LoadSlotCallback,
        on_quit: Callable[[], None],
    ) -> arcade.View:
        """Construct a startup main menu view bound to transition callbacks.

        Args:
            context: Shared GameContext carrying config, localization, save manager, and event bus.
            on_play: Callback invoked when starting a new game.
            on_load_slot: Callback invoked with a slot ID when loading a saved game.
            on_quit: Callback invoked when exiting the game.

        Returns:
            An Arcade View implementing MainMenuViewProtocol.
        """
        ...
