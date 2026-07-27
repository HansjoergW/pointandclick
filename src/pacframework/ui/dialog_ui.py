"""Dialog Textbox UI — Renders dialog overlays and speaker names.

Provides a bottom overlay box for displaying narrative dialogue lines,
speaker identifiers, and handling input advance events.
"""

import logging
from collections.abc import Callable

import arcade

logger = logging.getLogger(__name__)


class DialogUI:
    """Renders narrative dialogue text and speaker names at the bottom of the screen."""

    def __init__(self, box_height: int = 140, margin: int = 10) -> None:
        """Initialize the DialogUI overlay.

        Args:
            box_height: Height of the dialog box overlay in pixels.
            margin: Padding margin from screen edges.
        """
        self.box_height: int = box_height
        self.margin: int = margin
        self.active: bool = False
        self.speaker: str | None = None
        self.text: str = ""
        self.on_advance: Callable[[], None] | None = None

    def show_dialog(
        self,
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
        self.active = True
        logger.debug("Show dialog (speaker: %s): %s", speaker, text)

    def hide(self) -> None:
        """Hide/deactivate the dialogue box."""
        self.active = False
        self.speaker = None
        self.text = ""
        self.on_advance = None
        logger.debug("Dialog hidden")

    def advance(self) -> bool:
        """Advance or dismiss the active dialogue.

        Returns:
            True if dialogue was active and advanced, False otherwise.
        """
        if not self.active:
            return False

        callback = self.on_advance
        self.hide()
        if callback:
            callback()
        return True

    def draw(self, screen_width: int = 800, screen_height: int = 600) -> None:
        """Draw the dialogue textbox overlay if active.

        Args:
            screen_width: Width of the render window.
            screen_height: Height of the render window.
        """
        if not self.active or not self.text:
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
            text_start_y = y + height - 25
            if self.speaker:
                speaker_text = f"【 {self.speaker} 】"
                speaker_color = (255, 215, 0, 255)
                arcade.draw_text(
                    speaker_text,
                    x + 15,
                    text_start_y,
                    speaker_color,
                    font_size=13,
                    bold=True,
                )
                text_start_y -= 25

            # Draw Dialogue Text
            dialogue_color = (240, 240, 240, 255)
            arcade.draw_text(
                self.text,
                x + 15,
                text_start_y,
                dialogue_color,
                font_size=12,
                width=width - 30,
                multiline=True,
            )

            # Draw prompt hint in bottom right
            hint_text = "[ Klick / LEERTASTE zum Weiterschalten ]"
            hint_color = (160, 160, 160, 200)
            arcade.draw_text(
                hint_text,
                x + width - 15,
                y + 12,
                hint_color,
                font_size=9,
                anchor_x="right",
            )
        except RuntimeError as e:
            logger.debug("Skipping DialogUI draw (no window context): %s", e)

    def handle_click(self, x: float, y: float, screen_width: int = 800) -> bool:
        """Handle click event — advance dialogue if box was clicked or dialogue is active.

        Args:
            x: Click X coordinate.
            y: Click Y coordinate.
            screen_width: Screen width for bounds checking.

        Returns:
            True if click was handled by the dialog UI.
        """
        if not self.active:
            return False

        # If click is within dialog box or anywhere on screen while dialog active
        box_y_max = self.margin + self.box_height
        if 0 <= y <= box_y_max and 0 <= x <= screen_width:
            self.advance()
            return True

        # Click outside box while dialogue is open still advances dialogue
        self.advance()
        return True
