"""Dialog Textbox UI — Renders dialog overlays and speaker names.

Provides a bottom overlay section for displaying narrative dialogue lines,
speaker identifiers, and handling input advance events natively in Arcade.
"""

import logging
from collections.abc import Callable

import arcade

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.ui.protocols import DialogUIProtocol

logger = logging.getLogger(__name__)


class DefaultDialogUI(DialogUIProtocol):
    """Presentation UI rendering dialogue text and speaker names at the bottom of the screen."""

    def __init__(
        self,
        *,
        box_height: int = 90,
        margin: int = 10,
        screen_width: int = 640,
        loc: LocalizationManager | None = None,
    ) -> None:
        """Initialize the DialogUI overlay.

        Args:
            box_height: Height of the dialog box overlay in pixels.
            margin: Padding margin from screen edges.
            screen_width: Width of the viewport.
            loc: Optional LocalizationManager instance.
        """
        width = screen_width - (2 * margin)
        self.width = width
        self.height = box_height
        self.enabled = False

        self.box_height: int = box_height
        self.margin: int = margin
        self.loc: LocalizationManager | None = loc
        self._speaker: str | None = None
        self._text: str = ""
        self.on_advance: Callable[[], None] | None = None
        self._priority: int = 500

    @property
    def speaker(self) -> str | None:
        """Speaker name."""
        return self._speaker

    @speaker.setter
    def speaker(self, value: str | None) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set speaker name."""
        self._speaker = value

    @property
    def text(self) -> str:
        """Current dialog text."""
        return self._text

    @text.setter
    def text(self, value: str) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set dialog text."""
        self._text = value

    @property
    def priority(self) -> int:
        """Return layer priority (default 500 for narrative dialogs)."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def is_visible(self) -> bool:
        """Whether the dialogue UI is visible."""
        return self.enabled

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status."""
        self.enabled = value

    @property
    def is_modal(self) -> bool:
        """Whether this UI element is modal (always True for DefaultDialogUI)."""
        return True

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this UI element pauses background gameplay (False for narrative dialogues)."""
        return False

    @property
    def active(self) -> bool:
        """Check if dialogue section is active."""
        return self.enabled

    @active.setter
    def active(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set dialogue section active status."""
        self.enabled = value

    def show_dialog(
        self,
        *,
        text: str,
        speaker: str | None = None,
        on_advance: Callable[[], None] | None = None,
    ) -> None:
        """Activate and set content for the dialogue display.

        Args:
            text: Dialogue text message.
            speaker: Optional name of the speaker / NPC.
            on_advance: Optional callback invoked when advancing/closing dialogue.
        """
        self.text = text
        self.speaker = speaker
        self.on_advance = on_advance
        self.enabled = True
        logger.debug("Show dialog (speaker: %s): %s", speaker, text)

    def hide(self) -> None:
        """Hide/deactivate the dialogue box."""
        self.enabled = False
        self.speaker = None
        self.text = ""
        self.on_advance = None
        logger.debug("Dialog hidden")

    def advance(self) -> bool:
        """Advance or dismiss the active dialogue.

        Returns:
            True if dialogue was active and advanced, False otherwise.
        """
        if not self.enabled:
            return False

        callback = self.on_advance
        self.hide()
        if callback:
            callback()
        return True

    def update(self, *, delta_time: float) -> None:
        """Advance typewriter animation or timers.

        Args:
            delta_time: Time elapsed in seconds since the last frame.
        """
        pass

    def on_draw(self) -> None:
        """Draw the dialogue textbox overlay if active."""
        self.draw(
            screen_width=self.width + 2 * self.margin,
            screen_height=self.height + 2 * self.margin,
        )

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the dialogue box graphics and text.

        Args:
            screen_width: Width of the render window.
            screen_height: Height of the render window.
        """
        if not self.enabled or not self.text:
            return

        try:
            x = self.margin
            y = self.margin
            width = screen_width - (2 * self.margin)
            height = self.box_height

            # Draw background overlay (dark semi-transparent box)
            rect = arcade.rect.LBWH(x, y, width, height)
            bg_color = (20, 24, 34, 220)
            arcade.draw_rect_filled(rect, bg_color)

            # Draw border (gold/amber)
            border_color = (220, 180, 80, 255)
            arcade.draw_rect_outline(rect, border_color, 2)

            # Draw Speaker Name (if present)
            text_start_y = y + height - 20
            if self.speaker:
                resolved_speaker = self.loc.t(key=self.speaker, default=self.speaker) if self.loc else self.speaker
                speaker_text = f"【 {resolved_speaker} 】"
                speaker_color = (255, 215, 0, 255)
                arcade.draw_text(
                    speaker_text,
                    x + 12,
                    text_start_y,
                    speaker_color,
                    font_size=11,
                    bold=True,
                )
                text_start_y -= 20

            # Draw Dialogue Text
            dialogue_color = (240, 240, 240, 255)
            resolved_text = self.loc.t(key=self.text, default=self.text) if self.loc else self.text
            arcade.draw_text(
                resolved_text,
                x + 12,
                text_start_y,
                dialogue_color,
                font_size=10,
                width=width - 24,
                multiline=True,
            )

            # Draw prompt hint in bottom right
            default_prompt = "[ Klick / LEERTASTE ]"
            hint_text = self.loc.t(key="ui.dialog.prompt", default=default_prompt) if self.loc else default_prompt
            hint_color = (160, 160, 160, 200)
            arcade.draw_text(
                hint_text,
                x + width - 12,
                y + 8,
                hint_color,
                font_size=8,
                anchor_x="right",
            )
        except RuntimeError as e:
            logger.debug("Skipping DialogUI draw (no window context): %s", e)

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse press inside modal dialogue section.

        Args:
            x: Screen X coordinate of the click.
            y: Screen Y coordinate of the click.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True if dialogue was active and consumed the click.
        """
        if not self.enabled:
            return False
        self.advance()
        return True

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release event.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button.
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
        """Handle key press inside modal dialogue section.

        Args:
            symbol: Key symbol pressed.
            modifiers: Active modifier keys.

        Returns:
            True if key event was handled by dialogue.
        """
        if not self.enabled:
            return False
        if symbol in (arcade.key.SPACE, arcade.key.ENTER):
            self.advance()
            return True
        return True

    def handle_click(self, *, position: Point | None = None, screen_width: int = 640) -> bool:
        """Handle click event for manual advance trigger.

        Args:
            position: Click Point coordinate (optional).
            screen_width: Screen width for bounds checking.

        Returns:
            True if click was handled by the dialog UI.
        """
        if not self.enabled:
            return False
        self.advance()
        return True
