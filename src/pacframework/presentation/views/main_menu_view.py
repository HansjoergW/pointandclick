"""PACMainMenuView — Default startup main menu view in the PAC Framework."""

import logging
from collections.abc import Callable
from dataclasses import dataclass

import arcade

from pacframework.core.context import GameContext
from pacframework.core.engine import PACGameConfig
from pacframework.exceptions import EngineError
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI, SaveLoadMode
from pacframework.presentation.viewport import ViewportManager, ViewportRect
from pacframework.presentation.views.protocols import LoadSlotCallback
from pacframework.rendering import load_static_image_texture

logger = logging.getLogger(__name__)

_BACKDROP_COLOR = (14, 18, 28, 255)
_TITLE_COLOR = (245, 248, 255, 255)
_BUTTON_BG_COLOR = (26, 32, 48, 235)
_BUTTON_SELECTED_BG_COLOR = (48, 64, 96, 245)
_BUTTON_BORDER_COLOR = (110, 130, 170, 255)
_BUTTON_SELECTED_BORDER_COLOR = (220, 232, 255, 255)
_BUTTON_TEXT_COLOR = (235, 240, 250, 255)


@dataclass(frozen=True, kw_only=True)
class _MenuButton:
    """Internal layout model for a clickable main menu button."""

    action_id: str
    label: str
    x: float
    y: float
    width: float
    height: float

    def contains(self, *, vx: float, vy: float) -> bool:
        """Return whether virtual coordinates lie within this button's bounds.

        Args:
            vx: Virtual canvas X coordinate.
            vy: Virtual canvas Y coordinate.

        Returns:
            True if (vx, vy) lies within the button rectangle.
        """
        return self.x <= vx <= self.x + self.width and self.y <= vy <= self.y + self.height


class PACMainMenuView(arcade.View):
    """Minimal default startup main menu view offering Play, Load, Language, and Quit."""

    def __init__(
        self,
        *,
        context: GameContext,
        on_play: Callable[[], None],
        on_load_slot: LoadSlotCallback,
        on_quit: Callable[[], None] | None = None,
    ) -> None:
        """Initialize the default startup main menu view.

        Args:
            context: Shared GameContext carrying configuration, localization, and save manager.
            on_play: Callback invoked when the player starts a new game.
            on_load_slot: Callback invoked with the selected save slot ID when loading a game.
            on_quit: Optional callback invoked when quitting (defaults to closing the active window).
        """
        try:
            super().__init__()
        except RuntimeError:
            self.window = None  # type: ignore[assignment]

        self.context: GameContext = context
        self.config: PACGameConfig = context.config
        self.loc = context.loc
        self._on_play: Callable[[], None] = on_play
        self._on_load_slot: LoadSlotCallback = on_load_slot
        self._on_quit: Callable[[], None] | None = on_quit

        self._virtual_width: int = self.config.virtual_width
        self._virtual_height: int = self.config.virtual_height
        self._viewport_rect: ViewportRect = ViewportRect(
            x=0,
            y=0,
            width=self._virtual_width,
            height=self._virtual_height,
            scale=1.0,
        )
        self._gui_camera: arcade.camera.Camera2D | None = None
        self._background_texture: arcade.Texture | None = None

        self._buttons: list[_MenuButton] = []
        self._selected_index: int = 0
        self._load_modal: SaveLoadModalUI = SaveLoadModalUI(
            save_manager=self.context.save_manager,
            screen_width=self._virtual_width,
            screen_height=self._virtual_height,
            loc=self.loc,
            on_load_slot=lambda slot_id: self._handle_load_slot(slot_id=slot_id),
            on_close=None,
        )
        self._rebuild_buttons()

    @property
    def title_text(self) -> str:
        """Return the resolved title displayed on the main menu."""
        if self.config.main_menu.title is not None:
            return self.config.main_menu.title
        return self.config.window.title

    @property
    def buttons(self) -> tuple[tuple[str, str], ...]:
        """Return ordered (action_id, label) pairs currently rendered on the menu."""
        return tuple((btn.action_id, btn.label) for btn in self._buttons)

    @property
    def selected_index(self) -> int:
        """Return the index of the currently highlighted menu button."""
        return self._selected_index

    @property
    def is_load_modal_open(self) -> bool:
        """Return whether the embedded Load Game modal overlay is currently visible."""
        return self._load_modal.is_visible

    @property
    def background_texture(self) -> arcade.Texture | None:
        """Return the loaded optional background texture, if any."""
        return self._background_texture

    def get_button_center(self, *, action_id: str) -> tuple[float, float]:
        """Return the virtual canvas center coordinates (x, y) for a named menu button.

        Args:
            action_id: Logical button identifier ('play', 'load', 'language', 'quit').

        Returns:
            Tuple of (center_x, center_y) in virtual canvas coordinates.

        Raises:
            KeyError: If no active button matches action_id.
        """
        for button in self._buttons:
            if button.action_id == action_id:
                return (button.x + button.width / 2.0, button.y + button.height / 2.0)
        raise KeyError(f"Main menu button '{action_id}' is not active.")

    def setup(self) -> None:
        """Initialize camera, optional background texture, button layout, and language listener."""
        self._setup_camera()
        self._load_background_texture()
        self._rebuild_buttons()
        if self.loc is not None:
            self.loc.add_language_changed_listener(listener=self._on_language_changed)

    def on_show_view(self) -> None:
        """Refresh viewport camera and language listener when this view becomes active."""
        self._setup_camera()
        self._rebuild_buttons()
        if self.loc is not None:
            self.loc.add_language_changed_listener(listener=self._on_language_changed)

    def on_hide_view(self) -> None:
        """Detach language listener when leaving the main menu view."""
        if self.loc is not None:
            self.loc.remove_language_changed_listener(listener=self._on_language_changed)

    def on_resize(self, width: int, height: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Recompute letterboxed viewport and GUI camera when the physical window resizes.

        Args:
            width: New physical window width.
            height: New physical window height.
        """
        self._setup_camera(window_width=width, window_height=height)

    def on_update(self, delta_time: float) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update embedded modal overlay state when open.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        if self._load_modal.is_visible:
            self._load_modal.update(delta_time=delta_time)

    def on_draw(self) -> None:
        """Render background, title, stacked action buttons, and active Load modal overlay."""
        self.clear()
        if self._gui_camera is not None:
            self._gui_camera.use()

        try:
            self._draw_background()
            self._draw_title()
            self._draw_buttons()
            if self._load_modal.is_visible:
                self._load_modal.on_draw()
        except RuntimeError as exc:
            logger.debug("Skipping PACMainMenuView draw (no active window context): %s", exc)

    def on_mouse_motion(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, dx: int, dy: int
    ) -> None:
        """Update button highlight or forward pointer motion to the open Load modal.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            dx: Horizontal mouse delta.
            dy: Vertical mouse delta.
        """
        vx, vy = self._screen_to_virtual(screen_x=float(x), screen_y=float(y))
        if self._load_modal.is_visible:
            self._load_modal.on_mouse_motion(x=vx, y=vy, dx=float(dx), dy=float(dy))
            return

        for idx, button in enumerate(self._buttons):
            if button.contains(vx=vx, vy=vy):
                self._selected_index = idx
                return

    def on_mouse_press(  # ruff: ignore[too-many-positional-arguments]
        self, x: int, y: int, button: int, modifiers: int
    ) -> None:
        """Activate clicked menu button or forward press to the open Load modal.

        Args:
            x: Physical mouse X coordinate.
            y: Physical mouse Y coordinate.
            button: Mouse button identifier.
            modifiers: Active keyboard modifier bitmask.
        """
        vx, vy = self._screen_to_virtual(screen_x=float(x), screen_y=float(y))
        if self._load_modal.is_visible:
            self._load_modal.on_mouse_press(x=vx, y=vy, button=button, modifiers=modifiers)
            return

        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        for idx, menu_button in enumerate(self._buttons):
            if menu_button.contains(vx=vx, vy=vy):
                self._selected_index = idx
                self._activate_action(action_id=menu_button.action_id)
                return

    def on_key_press(self, symbol: int, modifiers: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle keyboard navigation, button activation, or active Load modal keys.

        Args:
            symbol: Arcade key symbol.
            modifiers: Active keyboard modifier bitmask.
        """
        if self._load_modal.is_visible:
            self._load_modal.on_key_press(symbol=symbol, modifiers=modifiers)
            return

        if not self._buttons:
            return

        if symbol in (arcade.key.UP, arcade.key.W):
            self._selected_index = (self._selected_index - 1) % len(self._buttons)
        elif symbol in (arcade.key.DOWN, arcade.key.S):
            self._selected_index = (self._selected_index + 1) % len(self._buttons)
        elif symbol in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
            self._activate_action(action_id=self._buttons[self._selected_index].action_id)

    def _setup_camera(self, *, window_width: int | None = None, window_height: int | None = None) -> None:
        """Recalculate letterboxed viewport and GUI camera for current window dimensions."""
        try:
            if self.window is not None:
                win_w = window_width if window_width is not None else self.window.width
                win_h = window_height if window_height is not None else self.window.height
                self._viewport_rect = ViewportManager.compute_letterbox_viewport(
                    window_width=win_w,
                    window_height=win_h,
                    virtual_width=self._virtual_width,
                    virtual_height=self._virtual_height,
                )
                left = self._viewport_rect.x
                right = self._viewport_rect.x + self._viewport_rect.width
                bottom = self._viewport_rect.y
                top = self._viewport_rect.y + self._viewport_rect.height
                vp_lrbt = arcade.types.LRBT(left, right, bottom, top)
                self._gui_camera = arcade.camera.Camera2D(
                    viewport=vp_lrbt,
                    position=(self._virtual_width / 2.0, self._virtual_height / 2.0),
                    zoom=self._viewport_rect.scale,
                )
        except Exception:
            self._gui_camera = None

    def _screen_to_virtual(self, *, screen_x: float, screen_y: float) -> tuple[float, float]:
        """Convert physical window coordinates into virtual canvas coordinates."""
        return ViewportManager.screen_to_virtual(
            screen_pos=(screen_x, screen_y),
            viewport=self._viewport_rect,
            virtual_width=self._virtual_width,
            virtual_height=self._virtual_height,
            clamp=True,
        )

    def _load_background_texture(self) -> None:
        """Load optional declarative main menu background image texture."""
        bg_path = self.config.main_menu.background_image
        if not bg_path:
            self._background_texture = None
            return
        try:
            self._background_texture = load_static_image_texture(
                image=bg_path,
                assets_path=self.config.assets_dir,
            )
        except (EngineError, OSError) as exc:
            logger.warning("Failed to load main menu background image '%s': %s", bg_path, exc)
            self._background_texture = None

    def _t(self, *, key: str, default: str) -> str:
        """Translate a key via LocalizationManager when configured, otherwise return default."""
        if self.loc is None:
            return default
        return self.loc.t(key=key, default=default)

    def _format_language_label(self) -> str:
        """Resolve localized Language button label for the active language."""
        if self.loc is None:
            return "Language"
        available = self.loc.get_available_languages()
        active_name = self.loc.current_language
        for lang in available:
            if lang.code == self.loc.current_language:
                active_name = lang.name
                break
        return self.loc.t(key="ui.menu.language", default=f"Language: {active_name}")

    def _rebuild_buttons(self) -> None:
        """Compute vertically stacked button rectangles centered on the virtual canvas."""
        specs: list[tuple[str, str]] = [
            ("play", self._t(key="ui.menu.play", default="Play")),
            ("load", self._t(key="ui.menu.load", default="Load")),
        ]
        if self.loc is not None and len(self.loc.get_available_languages()) > 1:
            specs.append(("language", self._format_language_label()))
        specs.append(("quit", self._t(key="ui.menu.quit", default="Quit")))

        button_width = min(220.0, self._virtual_width * 0.45)
        button_height = max(28.0, min(42.0, self._virtual_height * 0.095))
        gap = max(8.0, button_height * 0.28)
        total_height = len(specs) * button_height + max(0, len(specs) - 1) * gap
        center_y = self._virtual_height * 0.42
        top_y = center_y + total_height / 2.0
        left_x = (self._virtual_width - button_width) / 2.0

        self._buttons = [
            _MenuButton(
                action_id=action_id,
                label=label,
                x=left_x,
                y=top_y - (idx + 1) * button_height - idx * gap,
                width=button_width,
                height=button_height,
            )
            for idx, (action_id, label) in enumerate(specs)
        ]
        if self._selected_index >= len(self._buttons):
            self._selected_index = 0

    def _draw_background(self) -> None:
        """Render the full-viewport background texture or dark backdrop color."""
        canvas_rect = arcade.rect.LBWH(0, 0, self._virtual_width, self._virtual_height)
        if self._background_texture is not None:
            arcade.draw_texture_rect(self._background_texture, canvas_rect)
        else:
            arcade.draw_rect_filled(canvas_rect, _BACKDROP_COLOR)

    def _draw_title(self) -> None:
        """Render the centered game title in the upper menu region."""
        title_font_size = max(16, min(36, int(self._virtual_height * 0.065)))
        arcade.draw_text(
            self.title_text,
            self._virtual_width / 2.0,
            self._virtual_height * 0.78,
            _TITLE_COLOR,
            font_size=title_font_size,
            bold=True,
            anchor_x="center",
            anchor_y="center",
        )

    def _draw_buttons(self) -> None:
        """Render all active vertically stacked menu buttons with highlight styling."""
        font_size = max(10, min(18, int(self._virtual_height * 0.032)))
        for idx, button in enumerate(self._buttons):
            is_selected = idx == self._selected_index
            rect = arcade.rect.LBWH(button.x, button.y, button.width, button.height)
            bg_color = _BUTTON_SELECTED_BG_COLOR if is_selected else _BUTTON_BG_COLOR
            border_color = _BUTTON_SELECTED_BORDER_COLOR if is_selected else _BUTTON_BORDER_COLOR
            border_width = 2.0 if is_selected else 1.0
            arcade.draw_rect_filled(rect, bg_color)
            arcade.draw_rect_outline(rect, border_color, border_width)
            arcade.draw_text(
                button.label,
                button.x + button.width / 2.0,
                button.y + button.height / 2.0,
                _BUTTON_TEXT_COLOR,
                font_size=font_size,
                bold=is_selected,
                anchor_x="center",
                anchor_y="center",
            )

    def _activate_action(self, *, action_id: str) -> None:
        """Dispatch a logical main menu action identifier."""
        if action_id == "play":
            self._on_play()
        elif action_id == "load":
            self._open_load_modal()
        elif action_id == "language":
            self._cycle_language()
        elif action_id == "quit":
            self._handle_quit()

    def _cycle_language(self) -> None:
        """Cycle to the next language declared in LocalizationManager."""
        if self.loc is None:
            return
        available = self.loc.get_available_languages()
        if len(available) <= 1:
            return
        codes = [lang.code for lang in available]
        current_idx = codes.index(self.loc.current_language) if self.loc.current_language in codes else -1
        next_code = codes[(current_idx + 1) % len(codes)]
        self.loc.set_language(lang_code=next_code)
        self._rebuild_buttons()

    def _on_language_changed(self, _lang_code: str) -> None:
        """Rebuild menu button labels whenever the active language changes."""
        self._rebuild_buttons()

    def _open_load_modal(self) -> None:
        """Open the embedded SaveLoadModalUI in LOAD mode."""
        self._load_modal.open(mode=SaveLoadMode.LOAD)

    def _handle_load_slot(self, *, slot_id: str) -> None:
        """Close the Load Game modal and delegate slot loading to the host callback."""
        self._load_modal.close()
        self._on_load_slot(slot_id=slot_id)

    def _handle_quit(self) -> None:
        """Invoke the configured quit callback or close the attached Arcade window."""
        if self._on_quit is not None:
            self._on_quit()
        elif self.window is not None:
            self.window.close()
