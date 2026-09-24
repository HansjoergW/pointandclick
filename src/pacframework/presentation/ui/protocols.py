"""Protocols defining UI component interfaces in the presentation layer."""

from collections.abc import Callable
from typing import Protocol, runtime_checkable

from pacframework.presentation.ui.models import MenuAction


@runtime_checkable
class UIElementProtocol(Protocol):
    """Unified protocol for presentation UI elements, overlays, and arcade.gui adapters."""

    @property
    def priority(self) -> int:
        """Z-Order / Layer priority (higher priority elements are drawn on top and receive input first)."""
        ...

    @property
    def is_visible(self) -> bool:
        """Whether the element is currently visible and should be drawn."""
        ...

    @property
    def is_modal(self) -> bool:
        """Whether the element is modal (captures input focus exclusively)."""
        ...

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this element pauses background gameplay updates (movement, timers, camera) when visible."""
        ...

    def update(self, *, delta_time: float) -> None:
        """Update element logic over time.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        ...

    def on_draw(self) -> None:
        """Draw the element onto the active GUI canvas."""
        ...

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse click in virtual GUI coordinates.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed by this element.
        """
        ...

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release in virtual GUI coordinates.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed by this element.
        """
        ...

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Handle mouse motion in virtual GUI coordinates.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            dx: Movement delta along horizontal axis.
            dy: Movement delta along vertical axis.

        Returns:
            True if event was consumed by this element.
        """
        ...

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle keyboard press.

        Args:
            symbol: Pressed key symbol.
            modifiers: Active modifier bit flags.

        Returns:
            True if event was consumed by this element.
        """
        ...


@runtime_checkable
class InventoryUIProtocol(UIElementProtocol, Protocol):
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
    def enabled(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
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


@runtime_checkable
class MenuUIProtocol(UIElementProtocol, Protocol):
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
    def enabled(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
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


@runtime_checkable
class DialogUIProtocol(UIElementProtocol, Protocol):
    """Protocol for dialogue box presentation overlays."""

    @property
    def active(self) -> bool:
        """Whether dialogue UI is currently displaying text and awaiting interaction."""
        ...

    @active.setter
    def active(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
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

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render dialog box and active text.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        ...
