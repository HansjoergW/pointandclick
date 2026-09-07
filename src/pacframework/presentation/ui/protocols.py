"""Protocols defining UI component interfaces in the presentation layer."""

from collections.abc import Callable
from typing import Protocol, runtime_checkable

from pacframework.presentation.ui.models import MenuAction


@runtime_checkable
class InventoryUIProtocol(Protocol):
    """Protocol for inventory presentation overlays."""

    @property
    def selected_item_id(self) -> str | None:
        """Currently selected item ID."""
        ...

    @property
    def hovered_item_id(self) -> str | None:
        """Currently hovered item ID."""
        ...

    @property
    def enabled(self) -> bool:
        """Whether the overlay is active/enabled."""
        ...

    @enabled.setter
    def enabled(self, value: bool) -> None:
        """Set enabled status."""
        ...

    @property
    def bar_height(self) -> int:
        """Height of inventory bar in pixels."""
        ...

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the inventory UI.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        ...

    def select_item(self, *, item_id: str | None) -> None:
        """Select an item or clear selection.

        Args:
            item_id: Unique identifier of the item or None to clear.
        """
        ...

    def clear_selection(self) -> None:
        """Deselect currently active inventory item."""
        ...

    def get_selected_item(self) -> str | None:
        """Retrieve currently active item ID.

        Returns:
            The selected item ID or None.
        """
        ...

    def on_draw(self) -> None:
        """Arcade section draw hook."""
        ...

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click events within inventory bounds.

        Args:
            x: Screen X coordinate of click.
            y: Screen Y coordinate of click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.
        """
        ...

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse hover/motion events.

        Args:
            x: Mouse X coordinate.
            y: Mouse Y coordinate.
            dx: Movement delta X.
            dy: Movement delta Y.
        """
        ...


@runtime_checkable
class MenuUIProtocol(Protocol):
    """Protocol for top menu bar presentation overlays."""

    @property
    def actions(self) -> list[MenuAction]:
        """List of configurable menu actions."""
        ...

    @property
    def enabled(self) -> bool:
        """Whether the menu bar overlay is active/enabled."""
        ...

    @enabled.setter
    def enabled(self, value: bool) -> None:
        """Set enabled status."""
        ...

    @property
    def bar_height(self) -> int:
        """Height of menu bar in pixels."""
        ...

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the menu bar UI.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        ...

    def on_draw(self) -> None:
        """Arcade section draw hook."""
        ...

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click events within menu bounds.

        Args:
            x: Screen X coordinate of click.
            y: Screen Y coordinate of click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.
        """
        ...

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse hover/motion events.

        Args:
            x: Mouse X coordinate.
            y: Mouse Y coordinate.
            dx: Movement delta X.
            dy: Movement delta Y.
        """
        ...


@runtime_checkable
class DialogUIProtocol(Protocol):
    """Protocol for dialogue box presentation overlays."""

    @property
    def active(self) -> bool:
        """Whether dialogue UI is currently displaying text and awaiting interaction."""
        ...

    @active.setter
    def active(self, value: bool) -> None:
        """Set active status."""
        ...

    @property
    def speaker(self) -> str | None:
        """Speaker name."""
        ...

    @property
    def text(self) -> str:
        """Current dialog text."""
        ...

    def show_dialog(
        self,
        *,
        text: str,
        speaker: str | None = None,
        on_advance: Callable[[], None] | None = None,
    ) -> None:
        """Display dialog text.

        Args:
            text: Message content.
            speaker: Speaker character name.
            on_advance: Optional callback invoked when advancing/dismissing dialogue.
        """
        ...

    def advance(self) -> bool:
        """Advance or dismiss current dialog message.

        Returns:
            True if advanced/dismissed successfully.
        """
        ...

    def update(self, *, delta_time: float) -> None:
        """Advance typewriter animation.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        ...

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render dialog box and active text.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        ...

    def on_draw(self) -> None:
        """Arcade section draw hook."""
        ...

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle mouse click to advance dialog.

        Args:
            x: Screen X coordinate of click.
            y: Screen Y coordinate of click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.
        """
        ...

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Handle keyboard input to advance dialog.

        Args:
            symbol: Key symbol pressed.
            modifiers: Active modifier keys.
        """
        ...
