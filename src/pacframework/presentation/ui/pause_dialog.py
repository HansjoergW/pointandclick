"""Pause Modal Dialog UI — Renders a modal pause overlay pausing background gameplay."""

import logging
from collections.abc import Callable

import arcade

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.presentation.ui.protocols import UIElementProtocol

logger = logging.getLogger(__name__)


class PauseModalUI(UIElementProtocol):
    """Modal overlay UI for pausing active gameplay."""

    def __init__(
        self,
        *,
        screen_width: int = 640,
        screen_height: int = 360,
        loc: LocalizationManager | None = None,
        on_close: Callable[[], None] | None = None,
    ) -> None:
        """Initialize the PauseModalUI overlay.

        Args:
            screen_width: Virtual screen width.
            screen_height: Virtual screen height.
            loc: Optional LocalizationManager instance.
            on_close: Callback invoked when the modal is closed / resumed.
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.loc = loc
        self.on_close = on_close

        self._priority: int = 1000
        self.enabled: bool = False

    @property
    def priority(self) -> int:
        """Return layer priority (default 1000 for modal overlays)."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def is_visible(self) -> bool:
        """Whether the modal dialog is open and visible."""
        return self.enabled

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status."""
        self.enabled = value

    @property
    def is_modal(self) -> bool:
        """Whether this UI element is modal (always True for PauseModalUI)."""
        return True

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this UI element pauses background gameplay (always True for PauseModalUI)."""
        return True

    @property
    def is_open(self) -> bool:
        """Whether the pause overlay is open."""
        return self.enabled

    def open(self) -> None:
        """Open the pause modal overlay."""
        self.enabled = True
        logger.info("Game paused (PauseModalUI opened)")

    def close(self) -> None:
        """Close the pause modal overlay and unpause gameplay."""
        if not self.enabled:
            return
        self.enabled = False
        logger.info("Game resumed (PauseModalUI closed)")
        if self.on_close:
            self.on_close()

    def update(self, *, delta_time: float) -> None:
        """Update overlay logic (no-op for static pause dialog).

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        pass

    def on_draw(self) -> None:
        """Draw the pause dialog overlay."""
        if not self.enabled:
            return

        try:
            # 1. Semi-transparent dark backdrop covering entire virtual screen
            screen_rect = arcade.rect.LBWH(0, 0, self.screen_width, self.screen_height)
            arcade.draw_rect_filled(screen_rect, (0, 0, 0, 180))

            # 2. Centered dialog box
            box_width = min(360, self.screen_width - 40)
            box_height = 140
            box_x = (self.screen_width - box_width) // 2
            box_y = (self.screen_height - box_height) // 2

            box_rect = arcade.rect.LBWH(box_x, box_y, box_width, box_height)
            arcade.draw_rect_filled(box_rect, (20, 24, 34, 230))
            arcade.draw_rect_outline(box_rect, (100, 120, 160, 255), 2.0)

            # 3. Localized Title
            title_text = self.loc.t(key="ui.pause.title", default="GAME PAUSED") if self.loc else "GAME PAUSED"
            arcade.draw_text(
                title_text,
                self.screen_width // 2,
                box_y + box_height - 40,
                (255, 255, 255, 255),
                font_size=16,
                bold=True,
                anchor_x="center",
                anchor_y="center",
            )

            # 4. Localized Resume Instructions Hint
            resume_default = "[ Click / SPACE / ESC / P to Resume ]"
            resume_text = self.loc.t(key="ui.pause.resume_hint", default=resume_default) if self.loc else resume_default
            arcade.draw_text(
                resume_text,
                self.screen_width // 2,
                box_y + 40,
                (200, 210, 230, 255),
                font_size=9,
                anchor_x="center",
                anchor_y="center",
            )
        except RuntimeError as e:
            logger.debug("Skipping PauseModalUI draw (no window context): %s", e)

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse click to resume gameplay.

        Args:
            x: Virtual click X coordinate.
            y: Virtual click Y coordinate.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True to consume event.
        """
        if not self.enabled:
            return False
        self.close()
        return True

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release event.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier keys.

        Returns:
            True if modal absorbed the event.
        """
        return self.enabled

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Handle mouse motion event.

        Args:
            x: Current mouse X coordinate.
            y: Current mouse Y coordinate.
            dx: Movement delta X.
            dy: Movement delta Y.

        Returns:
            True if modal absorbed the event.
        """
        return self.enabled

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle key press to resume gameplay.

        Args:
            symbol: Pressed keycode.
            modifiers: Active modifier keys.

        Returns:
            True if consumed.
        """
        if not self.enabled:
            return False

        # Resume on SPACE, ESC, ENTER, or P
        if symbol in (arcade.key.SPACE, arcade.key.ESCAPE, arcade.key.ENTER, arcade.key.P):
            self.close()
            return True

        # Any other key is consumed by modal to prevent background interaction
        return True
