"""Save/Load Modal Dialog UI — Renders a 10-slot save and load modal overlay.

Provides an Arcade section modal overlay displaying 10 save slots with
companion thumbnail previews, metadata, slot selection, overwrite confirmation,
and mode switching (SAVE vs LOAD).
"""

import logging
from collections.abc import Callable
from enum import StrEnum

import arcade

from pacframework.core.i18n.localization_manager import LocalizationManager
from pacframework.core.savegame.models import SaveMetadataModel
from pacframework.core.savegame.save_manager import SaveGameManager
from pacframework.presentation.ui.protocols import UIElementProtocol
from pacframework.presentation.ui.save_slot_card import SaveSlotCardRenderer

logger = logging.getLogger(__name__)


class SaveLoadMode(StrEnum):
    """Operation mode for the Save/Load modal dialog."""

    SAVE = "save"
    LOAD = "load"


class SaveLoadModalUI(UIElementProtocol):
    """Modal overlay UI for saving and loading games across 10 save slots."""

    def __init__(
        self,
        *,
        save_manager: SaveGameManager,
        screen_width: int = 640,
        screen_height: int = 360,
        loc: LocalizationManager | None = None,
        on_save_slot: Callable[[str], None] | None = None,
        on_load_slot: Callable[[str], None] | None = None,
        on_close: Callable[[], None] | None = None,
    ) -> None:
        """Initialize the SaveLoadModalUI overlay.

        Args:
            save_manager: Headless SaveGameManager instance.
            screen_width: Virtual screen width.
            screen_height: Virtual screen height.
            loc: Optional LocalizationManager instance.
            on_save_slot: Callback invoked when a slot save is confirmed.
            on_load_slot: Callback invoked when a slot load is confirmed.
            on_close: Callback invoked when the modal is closed.
        """
        self.save_manager = save_manager
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.loc = loc
        self.card_renderer: SaveSlotCardRenderer = SaveSlotCardRenderer(
            screen_width=screen_width,
            screen_height=screen_height,
            loc=loc,
        )

        self.on_save_slot = on_save_slot
        self.on_load_slot = on_load_slot
        self.on_close = on_close

        self.mode: SaveLoadMode = SaveLoadMode.SAVE
        self.selected_slot_id: str | None = None
        self.confirm_overwrite_slot_id: str | None = None
        self.cached_slots: dict[str, SaveMetadataModel] = {}
        self._thumbnail_textures: dict[str, arcade.Texture] = {}
        self._priority: int = 1000
        self.enabled: bool = False

    @property
    def priority(self) -> int:
        """Return layer priority (default 1000 for modal overlays)."""
        return self._priority

    @priority.setter
    def priority(self, value: int) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set layer priority."""
        self._priority = value

    @property
    def is_visible(self) -> bool:
        """Whether the modal dialog is open and visible."""
        return self.enabled

    @is_visible.setter
    def is_visible(self, value: bool) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Set visibility status."""
        self.enabled = value

    @property
    def is_modal(self) -> bool:
        """Whether this UI element is modal (always True for SaveLoadModalUI)."""
        return True

    @property
    def pauses_gameplay(self) -> bool:
        """Whether this UI element pauses background gameplay (always True for SaveLoadModalUI)."""
        return True

    @property
    def is_open(self) -> bool:
        """Whether the modal dialog is open and visible."""
        return self.enabled

    def open(self, *, mode: SaveLoadMode = SaveLoadMode.SAVE) -> None:
        """Open the modal dialog in SAVE or LOAD mode.

        Args:
            mode: SaveLoadMode.SAVE or SaveLoadMode.LOAD.
        """
        self.mode = mode
        self.selected_slot_id = None
        self.confirm_overwrite_slot_id = None
        self.enabled = True
        self.refresh_slots()

    def close(self) -> None:
        """Close and hide the modal dialog."""
        self.enabled = False
        self.confirm_overwrite_slot_id = None
        if self.on_close:
            self.on_close()

    def refresh_slots(self) -> None:
        """Refresh slot metadata and preload thumbnails."""
        self.cached_slots.clear()
        for meta in self.save_manager.list_slots():
            self.cached_slots[meta.slot_id] = meta

        # Preload textures for thumbnails if possible
        for slot_idx in range(1, 11):
            slot_id = f"slot_{slot_idx:02d}"
            thumb_path = self.save_manager.save_dir / f"{slot_id}.png"
            if thumb_path.is_file() and slot_id not in self._thumbnail_textures:
                try:
                    self._thumbnail_textures[slot_id] = arcade.load_texture(str(thumb_path))
                except Exception as e:
                    logger.debug("Could not load thumbnail for '%s': %s", slot_id, e)

    def _get_slot_id_from_index(self, *, index: int) -> str:
        """Convert a 0-based tile index (0..9) to slot ID 'slot_01'..'slot_10'.

        Args:
            index: 0-based tile index.

        Returns:
            Formatted slot identifier string.
        """
        return f"slot_{index + 1:02d}"

    def _get_tile_rect(self, *, index: int) -> arcade.types.Rect:
        """Calculate screen bounds for slot index (0..9 in a 2x5 grid).

        Args:
            index: 0-based tile index.

        Returns:
            Arcade Rect specifying slot tile layout bounds.
        """
        return self.card_renderer.get_tile_rect(index=index)

    def on_draw(self) -> None:
        """Render the modal save/load overlay and interactive slot tiles."""
        if not self.enabled:
            return

        # Semi-transparent dark backdrop
        screen_rect = arcade.rect.LBWH(0, 0, self.screen_width, self.screen_height)
        arcade.draw_rect_filled(screen_rect, (10, 14, 20, 220))

        # Title text
        title_key = "ui.save_load.title_save" if self.mode == SaveLoadMode.SAVE else "ui.save_load.title_load"
        title_default = "Save Game" if self.mode == SaveLoadMode.SAVE else "Load Game"
        title_text = self.loc.t(key=title_key, default=title_default) if self.loc else title_default
        arcade.draw_text(
            title_text,
            self.screen_width // 2,
            self.screen_height - 35,
            (255, 255, 255, 255),
            font_size=14,
            bold=True,
            anchor_x="center",
            anchor_y="center",
        )

        # Close hint
        close_hint = self.loc.t(key="ui.save_load.close_hint", default="[ESC] Close") if self.loc else "[ESC] Close"
        arcade.draw_text(
            close_hint,
            self.screen_width - 40,
            self.screen_height - 25,
            (180, 180, 180, 255),
            font_size=8,
            anchor_x="right",
            anchor_y="center",
        )

        # Draw 10 Slots (2x5 Grid)
        for i in range(10):
            slot_id = self._get_slot_id_from_index(index=i)
            rect = self._get_tile_rect(index=i)
            self.card_renderer.draw_slot_card(
                slot_id=slot_id,
                index=i + 1,
                rect=rect,
                meta=self.cached_slots.get(slot_id),
                is_selected=(self.selected_slot_id == slot_id),
                thumbnail_tex=self._thumbnail_textures.get(slot_id),
            )

        # Confirmation overlay if overwrite pending
        if self.confirm_overwrite_slot_id:
            self._draw_overwrite_prompt()

    def _draw_overwrite_prompt(self) -> None:
        """Render the overwrite confirmation popup."""
        dialog_rect = arcade.rect.LBWH(
            (self.screen_width - 300) // 2,
            (self.screen_height - 120) // 2,
            300,
            120,
        )
        arcade.draw_rect_filled(dialog_rect, (15, 20, 30, 250))
        arcade.draw_rect_outline(dialog_rect, (255, 120, 50, 255), 2.0)

        prompt_template = (
            self.loc.t(
                key="ui.save_load.overwrite_prompt",
                default=f"{self.confirm_overwrite_slot_id} is already occupied!\nOverwrite?",
            )
            if self.loc
            else f"{self.confirm_overwrite_slot_id} is already occupied!\nOverwrite?"
        )
        prompt_msg = prompt_template.format(slot_id=self.confirm_overwrite_slot_id)
        arcade.draw_text(
            prompt_msg,
            self.screen_width // 2,
            self.screen_height // 2 + 15,
            (255, 255, 255, 255),
            font_size=9,
            bold=True,
            anchor_x="center",
            anchor_y="center",
            align="center",
        )

        # Yes / No hints
        btn_y = (self.screen_height // 2) - 25
        btn_text = (
            self.loc.t(key="ui.save_load.overwrite_options", default="[ Y ] Yes, Overwrite        [ N / ESC ] Cancel")
            if self.loc
            else "[ Y ] Yes, Overwrite        [ N / ESC ] Cancel"
        )
        arcade.draw_text(
            btn_text,
            self.screen_width // 2,
            btn_y,
            (255, 200, 100, 255),
            font_size=8,
            anchor_x="center",
            anchor_y="center",
        )

    def update(self, *, delta_time: float) -> None:
        """Update modal dialog state over time.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        pass

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse click on slot tiles or confirmation dialog.

        Args:
            x: Click coordinate along the horizontal axis.
            y: Click coordinate along the vertical axis.
            button: Identifier of the mouse button pressed.
            modifiers: Modifier bit flags active during the press event.

        Returns:
            True if click was processed or modal absorbed the event.
        """
        if not self.enabled:
            return False

        if self.confirm_overwrite_slot_id:
            return True

        # Check clicks on the 10 slot tiles
        for i in range(10):
            rect = self._get_tile_rect(index=i)
            if rect.left <= x <= rect.right and rect.bottom <= y <= rect.top:
                slot_id = self._get_slot_id_from_index(index=i)
                self._handle_slot_selection(slot_id=slot_id)
                return True
        return True

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release event.

        Args:
            x: Click coordinate along the horizontal axis.
            y: Click coordinate along the vertical axis.
            button: Identifier of the mouse button.
            modifiers: Modifier bit flags active.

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

    def _handle_slot_selection(self, *, slot_id: str) -> None:
        """Handle selection of a slot ID based on current mode."""
        self.selected_slot_id = slot_id
        is_occupied = slot_id in self.cached_slots

        if self.mode == SaveLoadMode.SAVE:
            if is_occupied:
                # Trigger confirmation prompt
                self.confirm_overwrite_slot_id = slot_id
            else:
                self._confirm_save(slot_id=slot_id)
        elif self.mode == SaveLoadMode.LOAD:
            if is_occupied:
                self._confirm_load(slot_id=slot_id)
            else:
                logger.info("Cannot load from empty slot '%s'", slot_id)

    def _confirm_save(self, *, slot_id: str) -> None:
        """Execute save callback and close dialog."""
        self.confirm_overwrite_slot_id = None
        if self.on_save_slot:
            self.on_save_slot(slot_id)
        self.close()

    def _confirm_load(self, *, slot_id: str) -> None:
        """Execute load callback and close dialog."""
        if self.on_load_slot:
            self.on_load_slot(slot_id)
        self.close()

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle keyboard navigation and shortcuts.

        Args:
            symbol: Integer keycode of the pressed key.
            modifiers: Active modifier bit flags.

        Returns:
            True if key event was handled or modal absorbed the event.
        """
        if not self.enabled:
            return False

        # Confirm overwrite prompt keys
        if self.confirm_overwrite_slot_id:
            if symbol in (arcade.key.J, arcade.key.Y, arcade.key.ENTER):
                self._confirm_save(slot_id=self.confirm_overwrite_slot_id)
            elif symbol in (arcade.key.N, arcade.key.ESCAPE):
                self.confirm_overwrite_slot_id = None
            return True

        # Normal mode keys
        if symbol == arcade.key.ESCAPE:
            self.close()
            return True

        return True


__all__ = [
    "SaveLoadModalUI",
    "SaveLoadMode",
]
