"""Menu UI Bar — Renders a top menu bar overlay with configurable actions.

Provides a top bar overlay section displaying actions: Load, Save, Quit, About, etc.
"""

import logging
from collections.abc import Sequence

import arcade

from pacframework.presentation.ui.models import MenuAction

logger = logging.getLogger(__name__)


class DefaultMenuUI(arcade.Section):
    """Arcade Section rendering a top menu bar overlay when hovering near the top."""

    def __init__(
        self,
        actions: Sequence[MenuAction | str] | None = None,
        bar_height: int = 35,
        screen_width: int = 640,
        screen_height: int = 360,
    ) -> None:
        """Initialize the MenuUI section overlay.

        Args:
            actions: Optional sequence of MenuAction instances or label strings.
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
        self.actions: list[MenuAction] = self._normalize_actions(actions)

    @property
    def buttons(self) -> list[str]:
        """Backward compatible property exposing button label strings."""
        return [act.label for act in self.actions]

    @buttons.setter
    def buttons(self, value: Sequence[str]) -> None:
        """Backward compatible setter for button label strings."""
        self.actions = self._normalize_actions(value)

    @classmethod
    def _normalize_actions(cls, actions: Sequence[MenuAction | str] | None) -> list[MenuAction]:
        if actions is None:
            return [
                MenuAction(id="load", label="Load", callback=lambda: None),
                MenuAction(id="save", label="Save", callback=lambda: None),
                MenuAction(id="quit", label="Quit", callback=lambda: arcade.exit()),
                MenuAction(id="about", label="About", callback=lambda: None),
            ]
        normalized: list[MenuAction] = []
        for act in actions:
            if isinstance(act, MenuAction):
                normalized.append(act)
            else:
                lbl = str(act)
                cb = (lambda: arcade.exit()) if lbl == "Quit" else (lambda: None)
                normalized.append(MenuAction(id=lbl.lower(), label=lbl, callback=cb))
        return normalized

    def on_draw(self) -> None:
        """Draw the top menu bar overlay."""
        self.draw(int(self.width), int(self.bottom + self.height))

    def draw_background(self, screen_width: int, screen_height: int, bar_bottom: int) -> None:
        """Render the background bar and border."""
        bar_rect = arcade.rect.LBWH(0, bar_bottom, screen_width, self.bar_height)
        arcade.draw_rect_filled(bar_rect, (20, 24, 34, 230))
        arcade.draw_line(0, bar_bottom, screen_width, bar_bottom, (80, 90, 110, 255), 2)

    def draw_button(self, action: MenuAction, rect: arcade.types.Rect) -> None:
        """Render an individual menu action button."""
        arcade.draw_rect_outline(rect, (90, 100, 120, 255), 1.0)
        arcade.draw_text(
            action.label,
            rect.left + (rect.width // 2),
            rect.bottom + (rect.height // 2),
            (220, 220, 220, 255),
            font_size=9,
            anchor_x="center",
            anchor_y="center",
        )

    def draw(self, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the menu bar graphics and action options."""
        if not self.enabled:
            return

        try:
            bar_bottom = screen_height - self.bar_height
            self.draw_background(screen_width, screen_height, bar_bottom)

            start_x = 20
            button_width = 80
            slot_height = self.bar_height - 10
            slot_y = bar_bottom + 5

            for idx, act in enumerate(self.actions):
                btn_x = start_x + (idx * (button_width + 15))
                rect = arcade.rect.LBWH(btn_x, slot_y, button_width, slot_height)
                self.draw_button(act, rect)
        except RuntimeError as e:
            logger.debug("Skipping MenuUI draw (no window context): %s", e)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float) -> None:
        """Handle mouse motion in top menu bar."""
        pass

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int) -> None:
        """Handle click on menu buttons."""
        if not self.enabled:
            return

        bar_bottom = self.screen_height - self.bar_height
        slot_y = bar_bottom + 5
        slot_height = self.bar_height - 10
        start_x = 20
        button_width = 80

        for idx, act in enumerate(self.actions):
            btn_x = start_x + (idx * (button_width + 15))
            if btn_x <= x <= btn_x + button_width and slot_y <= y <= slot_y + slot_height:
                logger.info("Triggered menu action: %s (%s)", act.id, act.label)
                act.callback()


# Alias for backward compatibility
MenuUI = DefaultMenuUI
