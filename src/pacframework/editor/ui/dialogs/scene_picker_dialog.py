"""ScenePickerDialog modal overlay enabling fast scene search, filtering, and selection using arcade.gui."""

import contextlib
from collections.abc import Callable
from pathlib import Path

import arcade
import arcade.gui
from arcade.types.color import Color
from arcade.types.rect import XYWH

from pacframework.editor.ui.dialogs.scene_picker_dialog_builder import (
    _create_dialog_layout,
    _find_clicked_item_index,
    _populate_scene_items,
)


def _ensure_active_window(*, window: arcade.Window | None = None) -> arcade.Window:
    """Ensure an active Arcade window exists (creating headless window if necessary)."""
    try:
        return arcade.get_window()
    except (RuntimeError, TypeError):
        pass
    try:
        return arcade.open_window(width=1280, height=720, window_title="PAC Headless Window", visible=False)
    except Exception:
        if window is not None:
            return window
        raise


class ScenePickerDialog:
    """Modal overlay dialog displaying project scenes with arcade.gui components."""

    ITEM_HEIGHT: float = 30.0
    DIALOG_WIDTH: int = 640
    DIALOG_HEIGHT: int = 480

    def __init__(
        self,
        *,
        scenes: list[tuple[str, Path]] | None = None,
        on_scene_selected: Callable[[Path], None] | None = None,
        visible: bool = False,
        window: arcade.Window | None = None,
        ui_manager: arcade.gui.UIManager | None = None,
    ) -> None:
        """Initialize ScenePickerDialog with arcade.gui widgets.

        Args:
            scenes: Initial list of (scene_id, file_path) pairs.
            on_scene_selected: Optional callback invoked when a scene is confirmed.
            visible: Whether the dialog is initially visible.
            window: Optional Arcade Window instance.
            ui_manager: Optional pre-configured UIManager.
        """
        self._scenes: list[tuple[str, Path]] = scenes or []
        self._on_scene_selected = on_scene_selected
        self._visible: bool = False
        self._query: str = ""
        self._selected_index: int = 0

        active_win = _ensure_active_window(window=window)
        self._window = active_win
        if ui_manager is not None:
            self._ui_manager = ui_manager
        else:
            try:
                self._ui_manager = arcade.gui.UIManager(window=active_win)
            except (RuntimeError, TypeError):
                self._ui_manager = arcade.gui.UIManager()

        (
            self._root_layout,
            self._dialog_box,
            self._search_input,
            self._items_box,
            self._footer_layout,
        ) = _create_dialog_layout(
            dialog_width=self.DIALOG_WIDTH,
            on_search_changed=self._on_search_text_changed,
            on_confirm=self.confirm_selection,
            on_cancel=self.hide,
        )

        with contextlib.suppress(Exception):
            self._ui_manager.add(self._root_layout)

        self._rebuild_items_list()

        if visible:
            self.show()

    @property
    def ui_manager(self) -> arcade.gui.UIManager:
        """The underlying arcade.gui.UIManager."""
        return self._ui_manager

    @property
    def is_visible(self) -> bool:
        """Whether the dialog is currently visible."""
        return self._visible

    @property
    def query(self) -> str:
        """Current text search filter."""
        return self._query

    @property
    def selected_index(self) -> int:
        """Index of the currently focused scene item in filtered list."""
        return self._selected_index

    @property
    def filtered_scenes(self) -> list[tuple[str, Path]]:
        """List of scenes matching current search query."""
        if not self._query:
            return self._scenes
        q = self._query.lower()
        return [(sid, path) for sid, path in self._scenes if q in sid.lower() or q in path.name.lower()]

    def set_scenes(self, *, scenes: list[tuple[str, Path]]) -> None:
        """Update the list of available scenes and reset selection.

        Args:
            scenes: List of (scene_id, file_path) tuples.
        """
        self._scenes = scenes
        self._selected_index = 0
        self._rebuild_items_list()

    def show(self, *, scenes: list[tuple[str, Path]] | None = None) -> None:
        """Open the dialog, optionally updating the scenes list.

        Args:
            scenes: Optional new list of (scene_id, file_path) tuples.
        """
        if scenes is not None:
            self._scenes = scenes
        self._visible = True
        self._query = ""
        self._selected_index = 0
        self._search_input.text = ""
        self._rebuild_items_list()

        with contextlib.suppress(Exception):
            self._ui_manager.enable()

        with contextlib.suppress(Exception):
            self._search_input.activate()

    def hide(self) -> None:
        """Close the dialog and disable the UIManager."""
        self._visible = False
        self._query = ""
        self._selected_index = 0
        self._search_input.text = ""
        self._rebuild_items_list()

        with contextlib.suppress(Exception):
            self._search_input.deactivate()

        with contextlib.suppress(Exception):
            self._ui_manager.disable()

    def on_text(self, *, text: str) -> bool:
        """Handle character input for the filter query.

        Args:
            text: Typed character sequence.

        Returns:
            True if consumed by the dialog.
        """
        if not self._visible:
            return False
        printable = "".join(c for c in text if c.isprintable())
        if printable:
            self._query += printable
            self._search_input.text = self._query
            self._clamp_selected_index()
            self._rebuild_items_list()
            return True
        return False

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle navigation, deletion, confirmation, and dismissal keys."""
        if not self._visible:
            return False

        if symbol == arcade.key.ESCAPE:
            self.hide()
            return True

        if symbol == arcade.key.BACKSPACE:
            if self._query:
                self._query = self._query[:-1]
                self._search_input.text = self._query
                self._clamp_selected_index()
                self._rebuild_items_list()
            return True

        filtered = self.filtered_scenes
        if not filtered:
            return True

        if symbol in (arcade.key.UP, arcade.key.K):
            self._selected_index = (self._selected_index - 1) % len(filtered)
            self._rebuild_items_list()
            return True

        if symbol in (arcade.key.DOWN, arcade.key.J):
            self._selected_index = (self._selected_index + 1) % len(filtered)
            self._rebuild_items_list()
            return True

        if symbol in (arcade.key.ENTER, arcade.key.NUM_ENTER):
            self.confirm_selection()
            return True

        return True

    def on_mouse_scroll(self, *, x: float, y: float, scroll_x: float, scroll_y: float) -> bool:
        """Handle mouse wheel scrolling through filtered scenes list."""
        if not self._visible:
            return False
        filtered = self.filtered_scenes
        if not filtered:
            return True
        if scroll_y > 0:
            self._selected_index = max(0, self._selected_index - 1)
            self._rebuild_items_list()
        elif scroll_y < 0:
            self._selected_index = min(len(filtered) - 1, self._selected_index + 1)
            self._rebuild_items_list()
        return True

    def on_mouse_press(
        self,
        *,
        x: float,
        y: float,
        button: int,
        modifiers: int,
        screen_width: float,
        screen_height: float,
    ) -> bool:
        """Handle mouse clicks within the dialog, supporting click selection and confirm.

        Args:
            x: Screen mouse X coordinate.
            y: Screen mouse Y coordinate.
            button: Clicked mouse button.
            modifiers: Key modifiers.
            screen_width: Viewport width.
            screen_height: Viewport height.

        Returns:
            True if click was consumed by the modal dialog.
        """
        if not self._visible:
            return False

        dialog_w = min(float(self.DIALOG_WIDTH), screen_width - 40.0)
        dialog_h = min(float(self.DIALOG_HEIGHT), screen_height - 60.0)
        center_x = screen_width / 2.0
        center_y = screen_height / 2.0
        half_w = dialog_w / 2.0
        half_h = dialog_h / 2.0

        # Click outside modal dialog box: dismiss
        if x < center_x - half_w or x > center_x + half_w or y < center_y - half_h or y > center_y + half_h:
            self.hide()
            return True

        if button != arcade.MOUSE_BUTTON_LEFT:
            return True

        # Dispatch click to UIManager widgets
        with contextlib.suppress(Exception):
            consumed = self._ui_manager.on_mouse_press(int(x), int(y), button, modifiers)
            if consumed:
                return True

        # Check item list buttons fallback
        hit_idx = _find_clicked_item_index(
            x=x,
            y=y,
            center_x=center_x,
            center_y=center_y,
            half_w=half_w,
            half_h=half_h,
            filtered_count=len(self.filtered_scenes),
            selected_index=self._selected_index,
            item_height=self.ITEM_HEIGHT,
        )
        if hit_idx is not None:
            if self._selected_index == hit_idx:
                self.confirm_selection()
            else:
                self._selected_index = hit_idx
                self._rebuild_items_list()
        return True

    def on_mouse_release(
        self,
        *,
        x: float,
        y: float,
        button: int,
        modifiers: int,
    ) -> bool:
        """Handle mouse release within the dialog.

        Args:
            x: Screen mouse X coordinate.
            y: Screen mouse Y coordinate.
            button: Clicked mouse button.
            modifiers: Key modifiers.

        Returns:
            True if consumed by the modal dialog.
        """
        if not self._visible:
            return False
        with contextlib.suppress(Exception):
            self._ui_manager.on_mouse_release(int(x), int(y), button, modifiers)
        return True

    def on_resize(self, *, width: int, height: int) -> None:
        """Resize UIManager surfaces on window resize.

        Args:
            width: New width in pixels.
            height: New height in pixels.
        """
        with contextlib.suppress(Exception):
            self._ui_manager.on_resize(width, height)

    def confirm_selection(self) -> None:
        """Confirm the currently selected scene and invoke callback."""
        filtered = self.filtered_scenes
        if 0 <= self._selected_index < len(filtered):
            chosen = filtered[self._selected_index][1]
            self.hide()
            if self._on_scene_selected is not None:
                self._on_scene_selected(chosen)

    def _clamp_selected_index(self) -> None:
        filtered = self.filtered_scenes
        if not filtered:
            self._selected_index = 0
        elif self._selected_index >= len(filtered):
            self._selected_index = len(filtered) - 1

    def _on_search_text_changed(self, event: arcade.gui.UIOnChangeEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Update query and rebuild item list on UIInputText change."""
        self._query = str(event.new_value)
        self._clamp_selected_index()
        self._rebuild_items_list()

    def _rebuild_items_list(self) -> None:
        """Reconstruct the scene button list in _items_box matching filtered scenes."""
        _populate_scene_items(
            items_box=self._items_box,
            filtered_scenes=self.filtered_scenes,
            selected_index=self._selected_index,
            dialog_width=self.DIALOG_WIDTH,
            item_height=self.ITEM_HEIGHT,
            on_select_item=self._on_item_selected,
            on_confirm_item=lambda _idx: self.confirm_selection(),
        )

    def _on_item_selected(self, idx: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        self._selected_index = idx
        self._rebuild_items_list()

    def draw(self, *, screen_width: float, screen_height: float) -> None:
        """Render the modal dialog.

        Args:
            screen_width: Viewport width.
            screen_height: Viewport height.
        """
        if not self._visible:
            return

        # Dimmed backdrop
        arcade.draw_rect_filled(
            rect=XYWH(screen_width / 2.0, screen_height / 2.0, screen_width, screen_height),
            color=Color(0, 0, 0, 180),
        )

        # Draw UIManager widgets
        with contextlib.suppress(Exception):
            self._ui_manager.draw()
