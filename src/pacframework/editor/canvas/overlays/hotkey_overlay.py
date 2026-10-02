"""Hotkey Legend Overlay rendering keyboard shortcuts and interaction guidance."""

import arcade
from arcade.types.rect import XYWH


class HotkeyOverlay:
    """Semi-transparent modal overlay showing keyboard shortcuts and mouse bindings."""

    def __init__(self, *, visible: bool = False) -> None:
        """Initialize HotkeyOverlay.

        Args:
            visible: Whether the overlay is initially shown.
        """
        self._visible = visible
        self._lines: list[tuple[str, str]] = [
            ("F1 / ?", "Toggle this shortcut cheat sheet"),
            ("F5", "Enter Play/Debug simulation mode"),
            ("Esc", "Return to editor / Clear selection"),
            ("Ctrl+S", "Save scene definition to disk"),
            ("Ctrl+Z / Ctrl+Y", "Undo / Redo scene modification"),
            ("B / F", "Toggle Background / Foreground layer"),
            ("W / H", "Toggle Walkbox / Hotspot outlines"),
            ("G", "Toggle Alignment Grid"),
            ("Space + Left Drag", "Pan viewport camera"),
            ("Mouse Scroll", "Zoom in / out at cursor"),
            ("Left Click", "Select element / drag vertex"),
            ("Double Click Walkbox", "Insert vertex on closest segment"),
            ("Delete / Backspace", "Delete selected walkbox vertex"),
        ]

    @property
    def is_visible(self) -> bool:
        """Whether the overlay is currently visible."""
        return self._visible

    def toggle(self) -> bool:
        """Toggle the overlay visibility.

        Returns:
            The new visibility state (True if visible, False if hidden).
        """
        self._visible = not self._visible
        return self._visible

    def hide(self) -> None:
        """Hide the overlay."""
        self._visible = False

    def draw(self, *, screen_width: float, screen_height: float) -> None:
        """Draw the semi-transparent help legend.

        Args:
            screen_width: Current screen/window width in pixels.
            screen_height: Current screen/window height in pixels.
        """
        if not self._visible:
            return

        box_w = min(640.0, screen_width - 40.0)
        box_h = min(480.0, screen_height - 40.0)
        center_x = screen_width / 2.0
        center_y = screen_height / 2.0

        # Background dimmer rect
        dim_rect = XYWH(x=center_x, y=center_y, width=screen_width, height=screen_height)
        arcade.draw_rect_filled(rect=dim_rect, color=(0, 0, 0, 160))

        # Card container
        card_rect = XYWH(x=center_x, y=center_y, width=box_w, height=box_h)
        arcade.draw_rect_filled(rect=card_rect, color=(24, 28, 36, 240))
        arcade.draw_rect_outline(rect=card_rect, color=(80, 120, 180, 255), border_width=2)

        # Title
        arcade.draw_text(
            text="Scene Editor Shortcuts & Controls (Press F1 or Esc to close)",
            x=center_x - box_w / 2.0 + 20.0,
            y=center_y + box_h / 2.0 - 35.0,
            color=(220, 235, 255, 255),
            font_size=14,
            bold=True,
        )

        # Shortcut rows
        start_y = center_y + box_h / 2.0 - 70.0
        row_height = 28.0

        for idx, (shortcut, description) in enumerate(self._lines):
            row_y = start_y - (idx * row_height)
            if row_y < center_y - box_h / 2.0 + 20.0:
                break

            # Shortcut key badge
            arcade.draw_text(
                text=shortcut,
                x=center_x - box_w / 2.0 + 24.0,
                y=row_y,
                color=(255, 205, 100, 255),
                font_size=11,
                bold=True,
            )

            # Description
            arcade.draw_text(
                text=description,
                x=center_x - box_w / 2.0 + 240.0,
                y=row_y,
                color=(200, 210, 225, 255),
                font_size=11,
            )
