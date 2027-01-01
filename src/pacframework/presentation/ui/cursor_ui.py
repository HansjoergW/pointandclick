"""Context-aware hover cursor and floating world hotspot tooltip overlay."""

from __future__ import annotations

import contextlib
import logging
from pathlib import Path
from typing import Literal

import arcade
from arcade.types import LRBT, Rect

from pacframework.core.engine.cursor_config import CursorAssetConfig, CursorAssetKey, CursorConfig
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.ui.protocols import CursorState, CursorUIProtocol, HoverContext

logger = logging.getLogger(__name__)

_TOOLTIP_MARGIN: float = 8.0
_TOOLTIP_OFFSET_X: float = 16.0
_TOOLTIP_OFFSET_Y: float = 20.0
_TOOLTIP_PAD_X: float = 8.0
_TOOLTIP_PAD_Y: float = 5.0
_TOOLTIP_LINE_HEIGHT: float = 16.0
_TOOLTIP_CHAR_WIDTH: float = 7.2
_HELD_ITEM_SIZE: float = 24.0
_CURSOR_ASSET_KEYS: frozenset[str] = frozenset({"default", "walk", "look", "use", "talk", "exit"})


class DefaultCursorUI(CursorUIProtocol):
    """Default top-priority cursor and hover tooltip overlay implementing CursorUIProtocol."""

    def __init__(
        self,
        *,
        config: CursorConfig | None = None,
        assets_dir: Path | None = None,
        screen_size: tuple[int, int] = (1280, 720),
        interaction_mode: Literal["single_click", "two_button"] = "two_button",
        priority: int = 1000,
    ) -> None:
        """Initialize DefaultCursorUI.

        Args:
            config: CursorConfig controlling visibility, tooltip, verb hints, and custom assets.
            assets_dir: Root assets directory for resolving custom cursor and held item textures.
            screen_size: Virtual GUI dimensions (width, height) used for tooltip viewport clamping.
            interaction_mode: Active interaction mode ('two_button' or 'single_click').
            priority: UI draw priority (defaults to 1000 so cursor renders above HUD and modals).
        """
        self.config: CursorConfig = config or CursorConfig()
        self.assets_dir: Path | None = assets_dir
        self._screen_width: int = screen_size[0]
        self._screen_height: int = screen_size[1]
        self._interaction_mode: Literal["single_click", "two_button"] = interaction_mode
        self._priority: int = priority
        self._cursor_state: CursorState = "default"
        self._hover_context: HoverContext | None = None
        self._pointer_x: float = 0.0
        self._pointer_y: float = 0.0
        self._is_pointer_in_window: bool = False
        self._texture_cache: dict[str, arcade.Texture | None] = {}

    @property
    def priority(self) -> int:
        """Z-order priority (topmost visual overlay)."""
        return self._priority

    @property
    def is_visible(self) -> bool:
        """Whether custom cursor overlay should currently be drawn."""
        return self.config.enabled and self._is_pointer_in_window

    @property
    def is_modal(self) -> bool:
        """Cursor overlay is never modal."""
        return False

    @property
    def pauses_gameplay(self) -> bool:
        """Cursor overlay never pauses gameplay."""
        return False

    @property
    def cursor_state(self) -> CursorState:
        """Current logical cursor state."""
        return self._cursor_state

    @property
    def hover_context(self) -> HoverContext | None:
        """Current hover context snapshot, or None."""
        return self._hover_context

    @property
    def pointer_x(self) -> float:
        """Last recorded virtual GUI X pointer coordinate."""
        return self._pointer_x

    @property
    def pointer_y(self) -> float:
        """Last recorded virtual GUI Y pointer coordinate."""
        return self._pointer_y

    @property
    def is_pointer_in_window(self) -> bool:
        """Whether the pointer is currently inside the gameplay window."""
        return self._is_pointer_in_window

    def set_cursor_state(self, *, state: CursorState, hover: HoverContext | None = None) -> None:
        """Update the active cursor state and hover context.

        Args:
            state: Target CursorState value.
            hover: Optional HoverContext snapshot for tooltip and held-item rendering.
        """
        self._cursor_state = state
        self._hover_context = hover

    def set_pointer_position(self, *, position: Point) -> None:
        """Update virtual GUI pointer coordinates.

        Args:
            position: Virtual GUI pointer coordinate as a Point value object.
        """
        self._pointer_x = position.x
        self._pointer_y = position.y

    def set_pointer_in_window(self, *, in_window: bool) -> None:
        """Set whether the pointer resides within the window.

        Args:
            in_window: True when pointer is inside the window, False when leaving.
        """
        self._is_pointer_in_window = in_window

    def update(self, *, delta_time: float) -> None:
        """Update cursor state over time (no-op for static/vector cursor).

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        del delta_time

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Never consume mouse press events.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier flags.

        Returns:
            Always False.
        """
        del x, y, button, modifiers
        return False

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Never consume mouse release events.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            button: Mouse button identifier.
            modifiers: Active modifier flags.

        Returns:
            Always False.
        """
        del x, y, button, modifiers
        return False

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Track pointer coordinates without consuming motion events.

        Args:
            x: Virtual GUI X coordinate.
            y: Virtual GUI Y coordinate.
            dx: Horizontal movement delta.
            dy: Vertical movement delta.

        Returns:
            Always False.
        """
        del dx, dy
        self._pointer_x = x
        self._pointer_y = y
        self._is_pointer_in_window = True
        return False

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Never consume keyboard events.

        Args:
            symbol: Pressed key symbol.
            modifiers: Active modifier flags.

        Returns:
            Always False.
        """
        del symbol, modifiers
        return False

    def _load_texture(self, *, relative_path: str) -> arcade.Texture | None:
        """Resolve and cache a texture under assets_dir, returning None on missing file or error."""
        if relative_path in self._texture_cache:
            return self._texture_cache[relative_path]

        if self.assets_dir is None:
            self._texture_cache[relative_path] = None
            return None

        resolved = Path(relative_path)
        if not resolved.is_absolute():
            resolved = self.assets_dir / resolved

        if not resolved.is_file():
            self._texture_cache[relative_path] = None
            return None

        try:
            tex = arcade.load_texture(str(resolved))
        except Exception as exc:
            logger.warning("Failed to load cursor texture '%s': %s", resolved, exc)
            tex = None
        self._texture_cache[relative_path] = tex
        return tex

    def _resolve_asset_config(self) -> CursorAssetConfig | None:
        """Return configured CursorAssetConfig for current state (falling back to 'default' for 'item')."""
        if self._cursor_state in _CURSOR_ASSET_KEYS:
            key: CursorAssetKey = self._cursor_state  # type: ignore[assignment]
            return self.config.assets.get(key)
        return self.config.assets.get("default")

    def _draw_vector_cursor(self) -> None:
        """Draw a distinct built-in programmatic vector cursor icon for the active CursorState."""
        px, py = self._pointer_x, self._pointer_y
        state = self._cursor_state

        if state == "look":
            arcade.draw_circle_outline(center_x=px, center_y=py, radius=7.0, color=arcade.color.CYAN, border_width=2.0)
            arcade.draw_circle_filled(center_x=px, center_y=py, radius=2.5, color=arcade.color.WHITE)
            return

        if state == "talk":
            arcade.draw_rect_filled(
                rect=LRBT(left=px - 8.0, right=px + 8.0, bottom=py - 4.0, top=py + 8.0),
                color=arcade.color.GOLD,
            )
            arcade.draw_polygon_filled(
                point_list=[(px - 4.0, py - 4.0), (px, py - 4.0), (px - 6.0, py - 9.0)],
                color=arcade.color.GOLD,
            )
            return

        if state == "exit":
            arcade.draw_line(
                start_x=px - 7.0, start_y=py, end_x=px + 7.0, end_y=py, color=arcade.color.LIME, line_width=2.5
            )
            arcade.draw_polygon_filled(
                point_list=[(px + 7.0, py), (px + 2.0, py + 5.0), (px + 2.0, py - 5.0)],
                color=arcade.color.LIME,
            )
            return

        if state == "use":
            arcade.draw_circle_outline(
                center_x=px, center_y=py, radius=6.0, color=arcade.color.ORANGE, border_width=2.0
            )
            arcade.draw_line(
                start_x=px - 8.0, start_y=py, end_x=px + 8.0, end_y=py, color=arcade.color.ORANGE, line_width=1.5
            )
            return

        if state == "walk":
            arcade.draw_circle_outline(
                center_x=px, center_y=py, radius=6.0, color=arcade.color.LIGHT_GREEN, border_width=1.5
            )
            arcade.draw_circle_filled(center_x=px, center_y=py, radius=2.0, color=arcade.color.LIGHT_GREEN)
            return

        # Default / item pointer arrow
        arrow = [(px, py), (px, py - 14.0), (px + 4.0, py - 10.0), (px + 10.0, py - 10.0)]
        arcade.draw_polygon_filled(point_list=arrow, color=arcade.color.WHITE)
        arcade.draw_polygon_outline(point_list=arrow, color=arcade.color.BLACK, line_width=1.0)

    def _draw_cursor_icon(self) -> None:
        """Render custom cursor texture with pivot_offset or fall back to programmatic vector icon."""
        asset_cfg = self._resolve_asset_config()
        if asset_cfg is not None:
            tex = self._load_texture(relative_path=asset_cfg.image)
            if tex is not None:
                pivot_x, pivot_y = asset_cfg.pivot_offset
                left = self._pointer_x - float(pivot_x)
                top = self._pointer_y + float(pivot_y)
                rect = LRBT(
                    left=left,
                    right=left + float(tex.width),
                    bottom=top - float(tex.height),
                    top=top,
                )
                arcade.draw_texture_rect(texture=tex, rect=rect)
                return

        self._draw_vector_cursor()

    def _draw_held_item(self) -> None:
        """Render selected inventory item icon attached near the pointer when state is 'item'."""
        if self._cursor_state != "item" or self._hover_context is None:
            return

        cx = self._pointer_x + 14.0
        cy = self._pointer_y - 14.0
        half = _HELD_ITEM_SIZE / 2.0
        item_rect = LRBT(left=cx - half, right=cx + half, bottom=cy - half, top=cy + half)

        if self._hover_context.selected_item_icon:
            tex = self._load_texture(relative_path=self._hover_context.selected_item_icon)
            if tex is not None:
                arcade.draw_texture_rect(texture=tex, rect=item_rect)
                return

        arcade.draw_rect_filled(rect=item_rect, color=arcade.color.AMBER)
        arcade.draw_rect_outline(rect=item_rect, color=arcade.color.BLACK, border_width=1.0)

    def format_tooltip_lines(self, *, hover: HoverContext) -> list[str]:
        """Format hover tooltip primary label and optional LMB/RMB verb hint line.

        Args:
            hover: HoverContext snapshot for the currently hovered hotspot.

        Returns:
            List of 1 or 2 formatted tooltip lines, or empty list if no hotspot is hovered.
        """
        if not hover.hotspot_name:
            return []

        if hover.selected_item_name:
            return [f"Use {hover.selected_item_name} on {hover.hotspot_name}"]

        lines: list[str] = [hover.hotspot_name]
        if self.config.show_verb_hints and self._interaction_mode == "two_button":
            hints: list[str] = []
            if hover.primary_verb:
                hints.append(f"LMB: {hover.primary_verb.title()}")
            if hover.has_look:
                hints.append("RMB: Look")
            if hints:
                lines.append("  |  ".join(hints))
        return lines

    @staticmethod
    def clamp_tooltip_rect(
        *,
        pointer: Point,
        size: Dimension,
        viewport: Dimension,
    ) -> Rect:
        """Compute a viewport-clamped tooltip rectangle anchored near the pointer.

        Args:
            pointer: Virtual GUI pointer coordinate as a Point value object.
            size: Desired tooltip dimensions as a Dimension value object.
            viewport: Virtual GUI viewport dimensions as a Dimension value object.

        Returns:
            Clamped Rect staying within viewport margins.
        """
        left = pointer.x + _TOOLTIP_OFFSET_X
        bottom = pointer.y + _TOOLTIP_OFFSET_Y

        max_left = max(_TOOLTIP_MARGIN, float(viewport.width) - size.width - _TOOLTIP_MARGIN)
        max_bottom = max(_TOOLTIP_MARGIN, float(viewport.height) - size.height - _TOOLTIP_MARGIN)

        clamped_left = min(max(left, _TOOLTIP_MARGIN), max_left)
        clamped_bottom = min(max(bottom, _TOOLTIP_MARGIN), max_bottom)
        return LRBT(
            left=clamped_left,
            right=clamped_left + size.width,
            bottom=clamped_bottom,
            top=clamped_bottom + size.height,
        )

    def _draw_hover_tooltip(self, *, screen_width: int, screen_height: int) -> None:
        """Render viewport-clamped hover tooltip box and text when hovering a hotspot."""
        if not self.config.show_hover_tooltip or self._hover_context is None:
            return

        lines = self.format_tooltip_lines(hover=self._hover_context)
        if not lines:
            return

        max_chars = max(len(line) for line in lines)
        box_w = max(60.0, max_chars * _TOOLTIP_CHAR_WIDTH + _TOOLTIP_PAD_X * 2.0)
        box_h = len(lines) * _TOOLTIP_LINE_HEIGHT + _TOOLTIP_PAD_Y * 2.0

        rect = self.clamp_tooltip_rect(
            pointer=Point(x=self._pointer_x, y=self._pointer_y),
            size=Dimension(width=box_w, height=box_h),
            viewport=Dimension(width=float(screen_width), height=float(screen_height)),
        )
        arcade.draw_rect_filled(rect=rect, color=(20, 20, 28, 220))
        arcade.draw_rect_outline(rect=rect, color=(200, 200, 220, 255), border_width=1.0)

        for idx, line in enumerate(lines):
            text_y = rect.top - _TOOLTIP_PAD_Y - (idx + 1) * _TOOLTIP_LINE_HEIGHT + 3.0
            color = arcade.color.WHITE if idx == 0 else arcade.color.LIGHT_GRAY
            font_size = 11 if idx == 0 else 9
            arcade.draw_text(
                text=line,
                x=rect.left + _TOOLTIP_PAD_X,
                y=text_y,
                color=color,
                font_size=font_size,
            )

    def draw(self, *, screen_width: int, screen_height: int) -> None:
        """Render cursor icon, held item indicator, and hover tooltip.

        Args:
            screen_width: Virtual GUI viewport width.
            screen_height: Virtual GUI viewport height.
        """
        if not self.is_visible:
            return

        with contextlib.suppress(RuntimeError):
            self._draw_cursor_icon()
            self._draw_held_item()
            self._draw_hover_tooltip(screen_width=screen_width, screen_height=screen_height)

    def on_draw(self) -> None:
        """Draw the cursor overlay onto the active GUI canvas."""
        self.draw(screen_width=self._screen_width, screen_height=self._screen_height)


__all__ = ["DefaultCursorUI"]
