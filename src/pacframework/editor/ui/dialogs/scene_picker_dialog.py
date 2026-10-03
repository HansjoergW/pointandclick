"""ScenePickerDialog modal overlay enabling fast scene search, filtering, and selection."""

from collections.abc import Callable
from pathlib import Path

import arcade
from arcade.types.rect import XYWH


class ScenePickerDialog:
    """Modal overlay dialog displaying project scenes with text-based filtering."""

    def __init__(
        self,
        *,
        scenes: list[tuple[str, Path]] | None = None,
        on_scene_selected: Callable[[Path], None] | None = None,
        visible: bool = False,
    ) -> None:
        """Initialize ScenePickerDialog.

        Args:
            scenes: Initial list of (scene_id, file_path) pairs.
            on_scene_selected: Optional callback invoked when a scene is confirmed.
            visible: Whether the dialog is initially visible.
        """
        self._scenes: list[tuple[str, Path]] = scenes or []
        self._on_scene_selected = on_scene_selected
        self._visible = visible
        self._query: str = ""
        self._selected_index: int = 0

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

    def hide(self) -> None:
        """Close the dialog."""
        self._visible = False
        self._query = ""
        self._selected_index = 0

    def on_text(self, *, text: str) -> bool:
        """Handle character input for the filter query.

        Args:
            text: Typed character sequence.

        Returns:
            True if consumed by the dialog.
        """
        if not self._visible:
            return False
        # Filter out control characters
        printable = "".join(c for c in text if c.isprintable())
        if printable:
            self._query += printable
            self._clamp_selected_index()
            return True
        return False

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle navigation, deletion, confirmation, and dismissal keys.

        Args:
            symbol: Virtual key code.
            modifiers: Active modifier keys.

        Returns:
            True if consumed by the dialog.
        """
        if not self._visible:
            return False

        if symbol == arcade.key.ESCAPE:
            self.hide()
            return True

        if symbol == arcade.key.BACKSPACE:
            if self._query:
                self._query = self._query[:-1]
                self._clamp_selected_index()
            return True

        filtered = self.filtered_scenes
        if not filtered:
            return True

        if symbol in (arcade.key.UP, arcade.key.K):
            self._selected_index = (self._selected_index - 1) % len(filtered)
            return True

        if symbol in (arcade.key.DOWN, arcade.key.J):
            self._selected_index = (self._selected_index + 1) % len(filtered)
            return True

        if symbol in (arcade.key.ENTER, arcade.key.NUM_ENTER):
            self.confirm_selection()
            return True

        return True

    def on_mouse_scroll(self, *, x: float, y: float, scroll_x: float, scroll_y: float) -> bool:
        """Handle mouse wheel scrolling through filtered scenes list.

        Args:
            x: Screen mouse X coordinate.
            y: Screen mouse Y coordinate.
            scroll_x: Horizontal wheel movement.
            scroll_y: Vertical wheel movement delta.

        Returns:
            True if scroll was consumed by the dialog.
        """
        if not self._visible:
            return False
        filtered = self.filtered_scenes
        if not filtered:
            return True
        if scroll_y > 0:
            self._selected_index = max(0, self._selected_index - 1)
        elif scroll_y < 0:
            self._selected_index = min(len(filtered) - 1, self._selected_index + 1)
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

        dialog_w = min(680.0, screen_width - 40.0)
        dialog_h = min(480.0, screen_height - 60.0)
        center_x = screen_width / 2.0
        center_y = screen_height / 2.0
        half_w = dialog_w / 2.0
        half_h = dialog_h / 2.0

        # Click outside dialog: close dialog
        if x < center_x - half_w or x > center_x + half_w or y < center_y - half_h or y > center_y + half_h:
            self.hide()
            return True

        if button != arcade.MOUSE_BUTTON_LEFT:
            return True

        title_y = center_y + half_h - 28.0
        search_box_y = title_y - 34.0
        list_top_y = search_box_y - 28.0
        item_height = 26.0
        max_visible_items = max(1, int((list_top_y - (center_y - half_h + 20.0)) / item_height))

        filtered = self.filtered_scenes
        if not filtered:
            return True

        start_idx = 0
        if self._selected_index >= max_visible_items:
            start_idx = self._selected_index - max_visible_items + 1

        num_displayed = min(max_visible_items, len(filtered) - start_idx)
        for i in range(num_displayed):
            curr_idx = start_idx + i
            item_y = list_top_y - (i * item_height) - 10.0
            item_bottom = item_y - 4.0
            item_top = item_y + item_height - 4.0

            if item_bottom <= y <= item_top and (center_x - half_w + 20.0) <= x <= (center_x + half_w - 20.0):
                if self._selected_index == curr_idx:
                    # Clicking already selected item confirms it
                    self.confirm_selection()
                else:
                    self._selected_index = curr_idx
                return True

        return True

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
            color=(0, 0, 0, 180),
        )

        # Dialog Box Dimensions
        dialog_w = min(680.0, screen_width - 40.0)
        dialog_h = min(480.0, screen_height - 60.0)
        center_x = screen_width / 2.0
        center_y = screen_height / 2.0

        # Dialog background and border
        arcade.draw_rect_filled(
            rect=XYWH(center_x, center_y, dialog_w, dialog_h),
            color=(24, 28, 36, 245),
        )
        arcade.draw_rect_outline(
            rect=XYWH(center_x, center_y, dialog_w, dialog_h),
            color=(70, 130, 220, 255),
            border_width=2.0,
        )

        # Title bar
        title_y = center_y + dialog_h / 2.0 - 28.0
        arcade.draw_text(
            text="Select Scene (Type to filter, Up/Down to navigate, Enter to load, Esc to cancel)",
            x=center_x - dialog_w / 2.0 + 20.0,
            y=title_y,
            color=(220, 225, 235, 255),
            font_size=12,
            bold=True,
        )

        # Search bar box
        search_box_y = title_y - 34.0
        arcade.draw_rect_filled(
            rect=XYWH(center_x, search_box_y + 8.0, dialog_w - 40.0, 28.0),
            color=(12, 14, 18, 255),
        )
        arcade.draw_rect_outline(
            rect=XYWH(center_x, search_box_y + 8.0, dialog_w - 40.0, 28.0),
            color=(90, 100, 120, 255),
            border_width=1.0,
        )

        display_query = f"Search: {self._query}_"
        arcade.draw_text(
            text=display_query,
            x=center_x - dialog_w / 2.0 + 30.0,
            y=search_box_y,
            color=(100, 200, 255, 255),
            font_size=12,
        )

        # Scene items list
        filtered = self.filtered_scenes
        list_top_y = search_box_y - 28.0
        item_height = 26.0
        max_visible_items = int((list_top_y - (center_y - dialog_h / 2.0 + 20.0)) / item_height)

        if not filtered:
            arcade.draw_text(
                text="No matching scenes found.",
                x=center_x - dialog_w / 2.0 + 30.0,
                y=list_top_y - 20.0,
                color=(150, 160, 175, 255),
                font_size=12,
                italic=True,
            )
            return

        # Simple scroll window tracking selected_index
        start_idx = 0
        if self._selected_index >= max_visible_items:
            start_idx = self._selected_index - max_visible_items + 1

        for i in range(min(max_visible_items, len(filtered) - start_idx)):
            curr_idx = start_idx + i
            sid, path = filtered[curr_idx]
            item_y = list_top_y - (i * item_height) - 10.0

            is_selected = curr_idx == self._selected_index
            if is_selected:
                # Highlight bar
                arcade.draw_rect_filled(
                    rect=XYWH(center_x, item_y + 6.0, dialog_w - 40.0, item_height - 2.0),
                    color=(50, 90, 160, 200),
                )
                label_color = (255, 255, 255, 255)
                sub_color = (200, 220, 255, 255)
            else:
                label_color = (200, 210, 225, 255)
                sub_color = (120, 130, 145, 255)

            prefix = "▶ " if is_selected else "  "
            arcade.draw_text(
                text=f"{prefix}{sid}",
                x=center_x - dialog_w / 2.0 + 26.0,
                y=item_y,
                color=label_color,
                font_size=11,
                bold=is_selected,
            )

            # Filename on right
            rel_name = path.name
            arcade.draw_text(
                text=rel_name,
                x=center_x + dialog_w / 2.0 - 180.0,
                y=item_y,
                color=sub_color,
                font_size=10,
            )
