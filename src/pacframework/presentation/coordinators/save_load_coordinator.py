"""Coordinator for save/load state serialization, thumbnails and dialog management."""

from __future__ import annotations

import io
import logging
from collections.abc import Callable
from typing import TYPE_CHECKING

import arcade
from PIL import Image

from pacframework.core.events import (
    DialogType,
    GameLoadedEvent,
    GameSavedEvent,
    LoadGameRequestedEvent,
    OpenDialogRequestedEvent,
    SaveGameRequestedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.presentation.ui.save_load_dialog import SaveLoadMode

if TYPE_CHECKING:
    from pathlib import Path

    from pacframework.core.context import GameContext
    from pacframework.presentation.ui.manager import PriorityUIManager
    from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI

logger = logging.getLogger(__name__)


class SaveLoadCoordinator:
    """Orchestrates gameplay state saving, loading, screenshot capturing and dialogs."""

    def __init__(
        self,
        *,
        context: GameContext,
        event_bus: EventBus,
        save_load_dialog: SaveLoadModalUI,
        ui_manager: PriorityUIManager,
        playtime_provider: Callable[[], float],
        render_callback: Callable[[], None] | None = None,
        window: arcade.Window | None = None,
    ) -> None:
        """Initialize SaveLoadCoordinator.

        Args:
            context: GameContext holding core subsystems (save_manager, scene_manager, etc.).
            event_bus: EventBus for decoupled pub/sub.
            save_load_dialog: SaveLoadModalUI instance.
            ui_manager: PriorityUIManager for modal management.
            playtime_provider: Callable returning elapsed playtime in seconds.
            render_callback: Optional callable to trigger an off-dialog frame render for thumbnail capture.
            window: Optional arcade.Window reference for screen buffer capture.
        """
        self.context = context
        self.event_bus = event_bus
        self.save_load_dialog = save_load_dialog
        self.ui_manager = ui_manager
        self.playtime_provider = playtime_provider
        self.render_callback = render_callback
        self.window = window
        self._pending_save_thumbnail: bytes | None = None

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
        if not self.context.config.gameplay.allow_menu:
            return
        if event.dialog_type == DialogType.SAVE:
            self.open_save_dialog()
        elif event.dialog_type == DialogType.LOAD:
            self.open_load_dialog()

    def capture_thumbnail_bytes(self) -> bytes | None:
        """Capture and downscale current screen buffer to PNG bytes for save thumbnails.

        Returns:
            PNG byte string or None if headless/unavailable.
        """
        try:
            if self.window is not None:
                modal_was_enabled = self.save_load_dialog.enabled
                if modal_was_enabled:
                    self.save_load_dialog.enabled = False
                    if self.render_callback is not None:
                        self.render_callback()

                img = arcade.get_image()

                if modal_was_enabled:
                    self.save_load_dialog.enabled = True
                    if self.render_callback is not None:
                        self.render_callback()

                thumb = img.resize((320, 180), resample=Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                thumb.save(buf, format="PNG")
                return buf.getvalue()
        except Exception as e:
            logger.debug("Could not capture thumbnail: %s", e)
        return None

    def open_save_dialog(self) -> None:
        """Open the modal save dialog overlay after capturing a scene thumbnail."""
        self._pending_save_thumbnail = self.capture_thumbnail_bytes()
        self.save_load_dialog.open(mode=SaveLoadMode.SAVE)
        self.ui_manager.push_modal(modal=self.save_load_dialog)

    def open_load_dialog(self) -> None:
        """Open the modal load dialog overlay."""
        self.save_load_dialog.open(mode=SaveLoadMode.LOAD)
        self.ui_manager.push_modal(modal=self.save_load_dialog)

    def save_game(self, *, slot_id: str = "quicksave") -> Path:
        """Serialize and persist current gameplay state to a slot.

        Args:
            slot_id: Unique slot ID.

        Returns:
            Path of the written savegame file.
        """
        ctx = self.context
        scene_id = ctx.scene_manager.current_scene_id or ctx.config.starting_scene
        scene_title = scene_id

        ink_state = ctx.ink_runner.export_state() if ctx.ink_runner and ctx.ink_runner.story else ""
        metadata = SaveMetadataModel(
            slot_id=slot_id,
            playtime_seconds=self.playtime_provider(),
            scene_title=scene_title,
            scene_id=scene_id,
        )
        game_state = SaveGameDataModel(
            metadata=metadata,
            scene_id=scene_id,
            player_position=(ctx.player.position.x, ctx.player.position.y),
            player_facing=ctx.player.current_direction,
            inventory=list(ctx.inventory.items),
            ink_state=ink_state,
        )
        thumbnail = self._pending_save_thumbnail or self.capture_thumbnail_bytes()
        self._pending_save_thumbnail = None
        saved_path = ctx.save_manager.save_slot(slot_id=slot_id, game_state=game_state, thumbnail_data=thumbnail)
        logger.info("Saved game state to slot '%s' at: %s", slot_id, saved_path)

        if self.event_bus is not None:
            self.event_bus.publish(event=GameSavedEvent(slot_id=slot_id, filepath=saved_path))

        return saved_path

    def load_game(self, *, slot_id: str = "quicksave") -> None:
        """Load and restore gameplay state from a slot.

        Args:
            slot_id: Unique slot ID.
        """
        ctx = self.context
        # Gracefully stop current scene audio before loading
        if ctx.audio is not None:
            ctx.audio.stop_music(fade_out_sec=0.0)
            ctx.audio.stop_ambience(fade_out_sec=0.0)

        state = ctx.save_manager.load_slot(slot_id=slot_id)

        # Restore Scene and Player position via EventBus
        spawn_pos = Point(x=state.player_position[0], y=state.player_position[1])
        self.event_bus.publish(
            event=SceneChangeRequestedEvent(
                target_scene=state.scene_id,
                player_pos=spawn_pos,
            )
        )

        logger.info("Restored game state from slot '%s' (scene: %s)", slot_id, state.scene_id)
        self.event_bus.publish(event=GameLoadedEvent(slot_id=slot_id, state=state))
