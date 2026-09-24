"""Menu UI Bar — Renders a top menu bar overlay with configurable actions.

Provides a top bar overlay section displaying actions: Load, Save, Quit, About, etc.
"""

import logging
from collections.abc import Callable, Sequence

import arcade

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.presentation.ui.models import MenuAction
from pacframework.presentation.ui.protocols import MenuUIProtocol

logger = logging.getLogger(__name__)


class DefaultMenuUI(MenuUIProtocol):
    """Presentation UI rendering a top menu bar overlay when hovering near the top."""

    def __init__(
        self,
        *,
        actions: Sequence[MenuAction] | None = None,
        bar_height: int = 35,
        screen_width: int = 640,
        screen_height: int = 360,
        loc: LocalizationManager | None = None,
        on_save: Callable[[], None] | None = None,
        on_load: Callable[[], None] | None = None,
        on_pause: Callable[[], None] | None = None,
        on_action_sound: Callable[[], None] | None = None,
    ) -> None:
        """Initialize the MenuUI section overlay.

        Args:
            actions: Optional sequence of MenuAction instances.
            bar_height: Height of the top UI bar in pixels.
            screen_width: Viewport width.
            screen_height: Viewport height.
            loc: Optional LocalizationManager instance.
            on_save: Optional callback triggered by the Save menu action.
            on_load: Optional callback triggered by the Load menu action.
            on_pause: Optional callback triggered by the Pause menu action.
            on_action_sound: Optional callback triggered on interactive clicks.
        """
        self.width = screen_width
        self.height = bar_height
        self.bottom = screen_height - bar_height
        self._enabled = False

        self._bar_height: int = bar_height
        self.screen_width: int = screen_width
        self.screen_height: int = screen_height
        self.loc: LocalizationManager | None = loc
        self.on_save: Callable[[], None] | None = on_save
        self.on_load: Callable[[], None] | None = on_load
        self.on_pause: Callable[[], None] | None = on_pause
        self.on_action_sound: Callable[[], None] | None = on_action_sound
        self._actions: list[MenuAction] = list(actions) if actions is not None else self._default_actions()
        self._priority: int = 200
        if self.loc:
            self.loc.add_language_changed_listener(listener=self._on_language_changed)

    @property
    def actions(self) -> list[MenuAction]:
        """List of configurable menu actions."""
        return self._actions

    @actions.setter
    def actions(self, value: Sequence[MenuAction]) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set configurable menu actions."""
        self._actions = list(value)

    @property
    def bar_height(self) -> int:
        """Height of menu bar in pixels."""
        return self._bar_height

    @bar_height.setter
    def bar_height(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set menu bar height."""
        self._bar_height = value

    @property
    def priority(self) -> int:
        """Return layer priority (default 200 for top menu bar)."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def enabled(self) -> bool:
        """Whether the menu bar is enabled/visible."""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set enabled status."""
        self._enabled = value

    @property
    def is_visible(self) -> bool:
        """Whether the menu bar is visible."""
        return self._enabled

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status."""
        self._enabled = value

    @property
    def is_modal(self) -> bool:
        """Whether this UI element is modal (False for menu bar)."""
        return False

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this UI element pauses gameplay (False for menu bar)."""
        return False

    def _on_language_changed(self, lang_code: str = "") -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update default actions when language is changed."""
        self.actions = self._default_actions()

    def _toggle_language(self) -> None:
        """Cycle through available languages in the LocalizationManager."""
        if self.on_action_sound:
            self.on_action_sound()
        if not self.loc:
            return
        languages = self.loc.get_available_languages()
        if not languages:
            return
        codes = [lang.code for lang in languages]
        curr_idx = codes.index(self.loc.current_language) if self.loc.current_language in codes else 0
        next_code = codes[(curr_idx + 1) % len(codes)]
        self.loc.set_language(lang_code=next_code)

    def _default_actions(self) -> list[MenuAction]:
        load_lbl = self.loc.t(key="ui.menu.load", default="Load") if self.loc else "Load"
        save_lbl = self.loc.t(key="ui.menu.save", default="Save") if self.loc else "Save"
        quit_lbl = self.loc.t(key="ui.menu.quit", default="Quit") if self.loc else "Quit"
        pause_lbl = self.loc.t(key="ui.menu.pause", default="Pause") if self.loc else "Pause"

        curr_lang = self.loc.current_language.upper() if self.loc else "EN"
        lang_lbl = f"Lang: {curr_lang}"

        return [
            MenuAction(id="load", label=load_lbl, callback=self.on_load or (lambda: None)),
            MenuAction(id="save", label=save_lbl, callback=self.on_save or (lambda: None)),
            MenuAction(id="language", label=lang_lbl, callback=self._toggle_language),
            MenuAction(id="pause", label=pause_lbl, callback=self.on_pause or (lambda: None)),
            MenuAction(id="quit", label=quit_lbl, callback=lambda: arcade.exit()),
        ]

    def on_draw(self) -> None:
        """Draw the top menu bar overlay."""
        self.draw(screen_width=int(self.width), screen_height=int(self.bottom + self.height))

    def draw_background(self, *, screen_width: int, screen_height: int, bar_bottom: int) -> None:
        """Render the background bar and border.

        Args:
            screen_width: Width of the screen.
            screen_height: Height of the screen.
            bar_bottom: Bottom Y coordinate of the menu bar.
        """
        bar_rect = arcade.rect.LBWH(0, bar_bottom, screen_width, self.bar_height)
        arcade.draw_rect_filled(bar_rect, (20, 24, 34, 230))
        arcade.draw_line(0, bar_bottom, screen_width, bar_bottom, (80, 90, 110, 255), 2)

    def draw_button(self, *, action: MenuAction, rect: arcade.types.Rect) -> None:
        """Render an individual menu action button.

        Args:
            action: The menu action configuration.
            rect: Rectangular bounds for the button.
        """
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

    def draw(self, *, screen_width: int = 640, screen_height: int = 360) -> None:
        """Render the menu bar graphics and action options.

        Args:
            screen_width: Width of the render screen.
            screen_height: Height of the render screen.
        """
        if not self.enabled:
            return

        try:
            bar_bottom = screen_height - self.bar_height
            self.draw_background(screen_width=screen_width, screen_height=screen_height, bar_bottom=bar_bottom)

            start_x = 20
            button_width = 80
            slot_height = self.bar_height - 10
            slot_y = bar_bottom + 5

            for idx, act in enumerate(self.actions):
                btn_x = start_x + (idx * (button_width + 15))
                rect = arcade.rect.LBWH(btn_x, slot_y, button_width, slot_height)
                self.draw_button(action=act, rect=rect)
        except RuntimeError as e:
            logger.debug("Skipping MenuUI draw (no window context): %s", e)

    def update(self, *, delta_time: float) -> None:
        """Update menu UI state.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        pass

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Handle mouse motion inside top menu bar.

        Args:
            x: Mouse X coordinate.
            y: Mouse Y coordinate.
            dx: Movement delta X.
            dy: Movement delta Y.

        Returns:
            True if mouse is inside the menu bar bounds.
        """
        self.mouse_x = x
        self.mouse_y = y
        if not self.enabled:
            return False
        bar_bottom = self.screen_height - self.bar_height
        return y >= bar_bottom

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle click on menu buttons.

        Args:
            x: Mouse click X coordinate.
            y: Mouse click Y coordinate.
            button: Mouse button pressed.
            modifiers: Active modifier keys.

        Returns:
            True if click was inside menu bar and handled.
        """
        if not self.enabled:
            return False

        bar_bottom = self.screen_height - self.bar_height
        if y < bar_bottom:
            return False

        slot_y = bar_bottom + 5
        slot_height = self.bar_height - 10
        start_x = 20
        button_width = 80

        for idx, act in enumerate(self.actions):
            btn_x = start_x + (idx * (button_width + 15))
            if btn_x <= x <= btn_x + button_width and slot_y <= y <= slot_y + slot_height:
                logger.info("Triggered menu action: %s (%s)", act.id, act.label)
                act.callback()
                return True
        return True

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release event.

        Args:
            x: Screen X coordinate.
            y: Screen Y coordinate.
            button: Mouse button.
            modifiers: Active modifier keys.

        Returns:
            True if within menu bar bounds.
        """
        if not self.enabled:
            return False
        bar_bottom = self.screen_height - self.bar_height
        return y >= bar_bottom

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle key press event.

        Args:
            symbol: Pressed keycode.
            modifiers: Active modifier keys.

        Returns:
            True if handled.
        """
        return False
