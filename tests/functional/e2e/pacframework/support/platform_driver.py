"""Platform services sub-driver facade (audio, savegame, i18n) for pacframework E2E tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from pacframework.core.audio.driver import HeadlessAudioDriver
from pacframework.core.audio.models import AudioBus
from pacframework.core.events import LoadGameRequestedEvent, SaveGameRequestedEvent, SceneChangeRequestedEvent
from pacframework.core.savegame.models import SaveMetadataModel
from pacframework.exceptions import SaveGameError
from pacframework.presentation.views.gameplay_view import PACGameplayView


class PlatformAppDriver:
    """Composable audio, savegame, and i18n sub-driver for GameplayAppDriver."""

    def __init__(
        self,
        *,
        view: PACGameplayView,
        audio_driver: HeadlessAudioDriver,
        render_callback: Callable[[], None],
    ) -> None:
        """Initialize the Platform sub-driver bound to an active PACGameplayView.

        Args:
            view: Active gameplay view instance.
            audio_driver: HeadlessAudioDriver instance providing audio telemetry.
            render_callback: Callback to refresh headed windows after platform actions.
        """
        self._view = view
        self._audio_driver = audio_driver
        self._render_callback = render_callback

    # ------------------------------------------------------------------
    # Savegame operations
    # ------------------------------------------------------------------

    @staticmethod
    def _format_slot_id(*, slot: int) -> str:
        """Format numeric slot index into canonical slot identifier."""
        return f"slot_{slot:02d}"

    def save_to_slot(self, *, slot: int) -> Path:
        """Persist current runtime state into the specified numeric save slot.

        Args:
            slot: 1-based save slot number.

        Returns:
            Path to the written savegame file.
        """
        slot_id = self._format_slot_id(slot=slot)
        self._view.context.event_bus.publish(event=SaveGameRequestedEvent(slot_id=slot_id))
        self._render_callback()
        saved_path = self._view.context.save_manager.find_slot_file(slot_id=slot_id)
        if saved_path is None:
            raise SaveGameError(message=f"Expected saved file for slot '{slot_id}' to exist after save.")
        return saved_path

    def load_from_slot(self, *, slot: int) -> bool:
        """Load runtime state from the specified numeric save slot.

        Returns False without corrupting runtime state if the slot does not exist.

        Args:
            slot: 1-based save slot number.

        Returns:
            True if the slot existed and was loaded; False if the slot was empty/missing.
        """
        slot_id = self._format_slot_id(slot=slot)
        existed = self.slot_exists(slot=slot)
        try:
            self._view.context.event_bus.publish(event=LoadGameRequestedEvent(slot_id=slot_id))
        except SaveGameError:
            return False
        self._render_callback()
        return existed

    def slot_exists(self, *, slot: int) -> bool:
        """Return True if a save file exists for the given numeric slot."""
        slot_id = self._format_slot_id(slot=slot)
        return self._view.context.save_manager.slot_exists(slot_id=slot_id)

    def get_slot_metadata(self, *, slot: int) -> SaveMetadataModel | None:
        """Return the SaveMetadataModel for a numeric slot if present."""
        slot_id = self._format_slot_id(slot=slot)
        for meta in self._view.context.save_manager.list_slots():
            if meta.slot_id == slot_id:
                return meta
        return None

    def save_to_slot_json(self, *, slot: int) -> Path:
        """Persist current runtime state into a numeric slot in JSON format (use_yaml=False)."""
        slot_id = self._format_slot_id(slot=slot)
        yaml_path = self.save_to_slot(slot=slot)
        state = self._view.context.save_manager.load_slot(slot_id=slot_id)
        yaml_path.unlink(missing_ok=True)
        return self._view.context.save_manager.save_slot(slot_id=slot_id, game_state=state, use_yaml=False)

    def remove_inventory_item(self, *, item_id: str) -> None:
        """Remove an item from the active inventory to test savegame restoration."""
        self._view.context.inventory.remove_item(item_id=item_id)

    def add_inventory_item(self, *, item_id: str) -> None:
        """Add an item to the active inventory to test savegame restoration."""
        self._view.context.inventory.add_item(item_id=item_id)

    def set_custom_save_data(self, *, key: str, value: Any) -> None:
        """Set a custom data key on the SaveLoadCoordinator or context for persistence."""
        self._view.save_load_coordinator.custom_data[key] = value

    def get_custom_save_data(self, *, key: str) -> Any:
        """Return a custom data key from the SaveLoadCoordinator."""
        return self._view.save_load_coordinator.custom_data.get(key)

    def transition_to_scene(self, *, scene_id: str) -> None:
        """Request an immediate scene transition through EventBus.

        Args:
            scene_id: Target scene identifier.
        """
        self._view.context.event_bus.publish(event=SceneChangeRequestedEvent(target_scene=scene_id))
        self._render_callback()

    def get_ink_variable(self, *, name: str) -> Any:
        """Return the current value of an Ink story variable."""
        return self._view.context.ink_runner.get_variable(var_name=name)

    def set_ink_variable(self, *, name: str, value: Any) -> None:
        """Set an Ink story variable to a new value."""
        self._view.context.ink_runner.set_variable(var_name=name, value=value)

    # ------------------------------------------------------------------
    # i18n / Localization operations
    # ------------------------------------------------------------------

    def switch_language(self, *, lang: str) -> None:
        """Switch the active runtime language on LocalizationManager.

        Args:
            lang: Target ISO language code (e.g., ``"en"``, ``"de"``).
        """
        loc = self._view.context.loc
        if loc is None:
            raise RuntimeError("LocalizationManager is not configured in the active GameContext.")
        loc.set_language(lang_code=lang, notify=True)
        self._render_callback()

    @property
    def current_language(self) -> str:
        """Return the currently active language code."""
        loc = self._view.context.loc
        if loc is None:
            raise RuntimeError("LocalizationManager is not configured in the active GameContext.")
        return loc.current_language

    def register_language_listener(self, *, listener: Callable[[str], None]) -> None:
        """Register a listener invoked whenever the runtime language changes."""
        loc = self._view.context.loc
        if loc is None:
            raise RuntimeError("LocalizationManager is not configured in the active GameContext.")
        loc.add_language_changed_listener(listener=listener)

    def remove_language_listener(self, *, listener: Callable[[str], None]) -> None:
        """Unregister a previously registered language-change listener."""
        loc = self._view.context.loc
        if loc is None:
            raise RuntimeError("LocalizationManager is not configured in the active GameContext.")
        loc.remove_language_changed_listener(listener=listener)

    def resolve_translation(self, *, key: str, default: str | None = None) -> str:
        """Resolve a translation key through LocalizationManager with optional explicit default fallback.

        Args:
            key: Dot-separated translation key.
            default: Optional explicit fallback string when key is missing.

        Returns:
            Resolved localized string or fallback.
        """
        loc = self._view.context.loc
        if loc is None:
            raise RuntimeError("LocalizationManager is not configured in the active GameContext.")
        return loc.t(key=key, default=default)

    # ------------------------------------------------------------------
    # Audio operations & telemetry
    # ------------------------------------------------------------------

    def set_bus_volume(self, *, bus: str, volume: float) -> None:
        """Set volume for a named audio bus (e.g., ``"master"``, ``"music"``, ``"sfx"``).

        Args:
            bus: Audio bus name.
            volume: Volume multiplier in ``[0.0, 1.0]``.
        """
        self._view.context.audio.set_channel_volume(bus=bus, volume=volume)

    def get_bus_volume(self, *, bus: str) -> float:
        """Return effective volume for a named audio bus (factoring master & mute)."""
        return self._view.context.audio.calculate_bus_volume(bus=AudioBus(bus))

    def set_muted(self, *, muted: bool, bus: str = "master") -> None:
        """Mute or unmute an audio bus (defaults to ``"master"``).

        Args:
            muted: True to mute, False to unmute.
            bus: Audio bus name (default ``"master"``).
        """
        self._view.context.audio.set_channel_muted(bus=bus, muted=muted)

    @property
    def is_audio_ducked(self) -> bool:
        """Return True while AudioManager is ducking music/ambience for active dialogue."""
        return self._view.context.audio._is_ducked

    def play_voice(self, *, file_path: Path | str, volume: float = 1.0) -> None:
        """Play a voice clip on the VOICE bus, activating music/ambience ducking."""
        self._view.context.audio.play_voice(file_path=file_path, volume=volume)

    def set_ducking(self, *, ducked: bool) -> None:
        """Toggle music/ambience ducking state on AudioManager."""
        self._view.context.audio.set_ducking(ducked=ducked)

    def trigger_ducking(self, *, duration_sec: float, multiplier: float = 0.4) -> None:
        """Trigger timed music/ambience ducking that automatically restores after ``duration_sec``."""
        self._view.context.audio.trigger_ducking(multiplier=multiplier, duration_sec=duration_sec)

    @property
    def active_audio_tracks(self) -> list[dict[str, Any]]:
        """Return telemetry dictionaries for all currently active HeadlessAudioDriver handles."""
        return list(self._audio_driver.active_handles.values())

    def find_active_track(self, *, filename_substring: str) -> dict[str, Any] | None:
        """Return the first active audio track whose file path contains ``filename_substring``."""
        for track in self._audio_driver.active_handles.values():
            if filename_substring in str(track["file_path"]):
                return track
        return None

    def subscribe_event(self, *, event_type: type[Any], handler: Callable[..., None]) -> None:
        """Subscribe a listener to the active view's EventBus."""
        self._view.context.event_bus.subscribe(event_type=event_type, handler=handler)
