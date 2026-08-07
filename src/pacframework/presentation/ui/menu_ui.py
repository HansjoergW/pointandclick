"""Menu UI Bar — Renders a top menu bar overlay with placeholders.

Provides a top bar overlay section displaying placeholders: Load, Save, Quit, About.
"""

import logging

import arcade

logger = logging.getLogger(__name__)


class MenuUI(arcade.Section):
    """Arcade Section rendering a top menu bar overlay when hovering near the top."""

    def __init__(
        self,
        bar_height: int = 35,
        screen_width: int = 640,
        screen_height: int = 360,
    ) -> None:
        """Initialize the MenuUI section overlay.

        Args:
            bar_height: Height of the top UI bar in pixels.
            screen_width: Viewport width.
            screen_height: Viewport height.
        """
        top_y = screen_height - bar_height
        try:
            super().__init__(
                left=0,
                bottom=top_y,
                width=screen_width,
                height=bar_height,
                enabled=False,  # Hidden/disabled by default
            )
        except RuntimeError:
            self._left = 0
            self._bottom = top_y
            self._width = screen_width
            self._height = bar_height
            self._enabled = False

        self.bar_height: int = bar_height
        self.screen_width: int = screen_width
        self.screen_height: int = screen_height
        self.buttons: list[str] = ["Load", "Save", "Quit", "About"]

    def on_draw(self) -> None:
        """Draw the top menu bar overlay."""
        self.draw(int(self.width), int(self.bottom + self.height))

    def draw(self, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the menu bar graphics and placeholder options.

        Args:
            screen_width: Viewport width.
            screen_height: Viewport height.
        """
        if not self.enabled:
            return

        try:
            bar_bottom = screen_height - self.bar_height
            bar_rect = arcade.rect.LBWH(0, bar_bottom, screen_width, self.bar_height)

            # Draw background bar (dark semi-transparent)
            bg_color = (20, 24, 34, 230)
            arcade.draw_rect_filled(bar_rect, bg_color)

            # Draw top border line
            border_color = (80, 90, 110, 255)
            arcade.draw_line(0, bar_bottom, screen_width, bar_bottom, border_color, 2)

            # Draw Menu Items/Buttons
            start_x = 20
            button_width = 80
            slot_height = self.bar_height - 10
            slot_y = bar_bottom + 5

            for idx, btn_text in enumerate(self.buttons):
                btn_x = start_x + (idx * (button_width + 15))
                rect = arcade.rect.LBWH(btn_x, slot_y, button_width, slot_height)

                # Draw button outline & text
                arcade.draw_rect_outline(rect, (90, 100, 120, 255), 1.0)
                arcade.draw_text(
                    btn_text,
                    btn_x + (button_width // 2),
                    slot_y + (slot_height // 2),
                    (220, 220, 220, 255),
                    font_size=9,
                    anchor_x="center",
                    anchor_y="center",
                )
        except RuntimeError as e:
            logger.debug("Skipping MenuUI draw (no window context): %s", e)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle click on menu buttons."""
        if not self.enabled:
            return

        bar_bottom = self.screen_height - self.bar_height
        slot_y = bar_bottom + 5
        slot_height = self.bar_height - 10
        start_x = 20
        button_width = 80

        for idx, btn_text in enumerate(self.buttons):
            btn_x = start_x + (idx * (button_width + 15))
            if btn_x <= x <= btn_x + button_width and slot_y <= y <= slot_y + slot_height:
                logger.info("Clicked menu item: %s", btn_text)
                if btn_text == "Quit":
                    # Handle Quit action
                    arcade.exit()
