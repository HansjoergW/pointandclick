"""Coordinator for save/load state serialization, thumbnails and dialog management."""

from __future__ import annotations

import io
import logging
from typing import TYPE_CHECKING

import arcade
from PIL import Image

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.presentation.events import (
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    SaveGameRequestedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.presentation.ui.save_load_dialog import SaveLoadMode

if TYPE_CHECKING:
    from pathlib import Path

    from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class SaveLoadCoordinator:
    """Orchestrates gameplay state saving, loading, screenshot capturing and dialogs."""

    def __init__(
        self,
        *,
        view: PACGameplayView,
        event_bus: EventBus | None = None,
        save_load_dialog: SaveLoadModalUI | None = None,
    ) -> None:
        """Initialize SaveLoadCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: Optional EventBus for decoupled pub/sub.
            save_load_dialog: Optional SaveLoadModalUI instance.
        """
        self.view = view
        self.event_bus = event_bus
        self.save_load_dialog = save_load_dialog
        self._pending_save_thumbnail: bytes | None = None

        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=SaveGameRequestedEvent,
                handler=self._handle_save_game_request,
            )
            self.event_bus.subscribe(
                event_type=LoadGameRequestedEvent,
                handler=self._handle_load_game_request,
            )
            self.event_bus.subscribe(
                event_type=OpenDialogRequestedEvent,
                handler=self._handle_open_dialog_request,
            )

    def _handle_save_game_request(self, *, event: SaveGameRequestedEvent) -> None:
        self.save_game(slot_id=event.slot_id)

    def _handle_load_game_request(self, *, event: LoadGameRequestedEvent) -> None:
        self.load_game(slot_id=event.slot_id)

    def _handle_open_dialog_request(self, *, event: OpenDialogRequestedEvent) -> None:
        if event.dialog_type == DialogType.SAVE:
            self.open_save_dialog()
        elif event.dialog_type == DialogType.LOAD:
            self.open_load_dialog()

    def capture_thumbnail_bytes(self) -> bytes | None:
        """Capture and downscale current screen buffer to PNG bytes for save thumbnails.

        Returns:
            PNG byte string or None if headless/unavailable.
        """
        view = self.view
        try:
            if view.window is not None:
                modal_was_enabled = self.save_load_dialog is not None and self.save_load_dialog.enabled
                if modal_was_enabled and self.save_load_dialog is not None:
                    self.save_load_dialog.enabled = False
                    view.on_draw()

                img = arcade.get_image()

                if modal_was_enabled and self.save_load_dialog is not None:
                    self.save_load_dialog.enabled = True
                    view.on_draw()

                thumb = img.resize((320, 180), resample=Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                thumb.save(buf, format="PNG")
                return buf.getvalue()
        except Exception as e:
            logger.debug("Could not capture thumbnail: %s", e)
        return None

    def open_save_dialog(self) -> None:
        """Open the modal save dialog overlay after capturing a scene thumbnail."""
        view = self.view
        self._pending_save_thumbnail = self.capture_thumbnail_bytes()
        dialog = self.save_load_dialog or getattr(view, "save_load_dialog", None)
        if dialog is not None:
            dialog.open(mode=SaveLoadMode.SAVE)
            view.ui_manager.push_modal(modal=dialog)

    def open_load_dialog(self) -> None:
        """Open the modal load dialog overlay."""
        view = self.view
        dialog = self.save_load_dialog or getattr(view, "save_load_dialog", None)
        if dialog is not None:
            dialog.open(mode=SaveLoadMode.LOAD)
            view.ui_manager.push_modal(modal=dialog)

    def save_game(self, *, slot_id: str = "quicksave") -> Path:
        """Serialize and persist current gameplay state to a slot.

        Args:
            slot_id: Unique slot ID.

        Returns:
            Path of the written savegame file.
        """
        view = self.view
        scene_id = view.scene_manager.current_scene_id or view.config.starting_scene
        scene_title = scene_id

        ink_state = view.ink_runner.export_state() if view.ink_runner and view.ink_runner.story else ""
        metadata = SaveMetadataModel(
            slot_id=slot_id,
            playtime_seconds=view.playtime_seconds,
            scene_title=scene_title,
            scene_id=scene_id,
        )
        game_state = SaveGameDataModel(
            metadata=metadata,
            scene_id=scene_id,
            player_position=(view.player.position.x, view.player.position.y),
            player_facing=view.player.current_direction,
            inventory=list(view.inventory.items),
            ink_state=ink_state,
        )
        thumbnail = self._pending_save_thumbnail or self.capture_thumbnail_bytes()
        self._pending_save_thumbnail = None
        saved_path = view.save_manager.save_slot(slot_id=slot_id, game_state=game_state, thumbnail_data=thumbnail)
        logger.info("Saved game state to slot '%s' at: %s", slot_id, saved_path)

        if self.event_bus is not None:
            self.event_bus.publish(event=GameSavedEvent(slot_id=slot_id, filepath=saved_path))

        return saved_path

    def load_game(self, *, slot_id: str = "quicksave") -> None:
        """Load and restore gameplay state from a slot.

        Args:
            slot_id: Unique slot ID.
        """
        view = self.view
        # Gracefully stop current scene audio before loading
        if hasattr(view, "audio") and view.audio:
            view.audio.stop_music(fade_out_sec=0.0)
            view.audio.stop_ambience(fade_out_sec=0.0)

        state = view.save_manager.load_slot(slot_id=slot_id)

        # 1. Restore Ink narrative state
        if state.ink_state and view.ink_runner and isinstance(state.ink_state, str):
            view.ink_runner.import_state(state=state.ink_state)

        # 2. Restore Inventory items
        view.inventory.set_items(item_ids=state.inventory)

        # 3. Restore Scene and Player via EventBus or scene coordinator directly
        spawn_pos = Point(x=state.player_position[0], y=state.player_position[1])
        if self.event_bus is not None:
            self.event_bus.publish(
                event=SceneChangeRequestedEvent(
                    target_scene=state.scene_id,
                    player_pos=spawn_pos,
                )
            )
        else:
            view.scene_coordinator.change_scene(
                target_scene=state.scene_id,
                player_pos=spawn_pos,
            )

        view.player.current_direction = str(state.player_facing)
        view.playtime_seconds = state.metadata.playtime_seconds
        logger.info("Restored game state from slot '%s' (scene: %s)", slot_id, state.scene_id)

        if self.event_bus is not None:
            self.event_bus.publish(event=GameLoadedEvent(slot_id=slot_id))
