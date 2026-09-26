"""Coordinator for gameplay audio tracks, crossfading, preloading and spatial audio emitters."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pacframework.core.audio.models import AudioBus
from pacframework.core.events import PauseStateChangedEvent, SceneChangedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pathlib import Path

    from pacframework.core.scene.models import SceneModel
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class GameplayAudioCoordinator:
    """Orchestrates scene music, ambience loops, sfx preloading and real-time spatial emitters."""

    def __init__(self, *, view: PACGameplayView, event_bus: EventBus) -> None:
        """Initialize GameplayAudioCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: EventBus for decoupled pub/sub.
        """
        self.view = view
        self.event_bus = event_bus

        self.event_bus.subscribe(
            event_type=PauseStateChangedEvent,
            handler=self._handle_pause_state_changed,
        )
        self.event_bus.subscribe(
            event_type=SceneChangedEvent,
            handler=self._handle_scene_changed,
        )

    def _handle_pause_state_changed(self, *, event: PauseStateChangedEvent) -> None:
        """Mute or unmute master audio bus upon pause state change."""
        view = self.view
        if view.audio is not None:
            view.audio.set_channel_muted(bus=AudioBus.MASTER, muted=event.is_paused)

    def _handle_scene_changed(self, *, event: SceneChangedEvent) -> None:
        """Apply scene audio settings when a scene changes."""
        self.apply_scene_audio(scene=event.scene)

    def preload_audio(self) -> None:
        """Preload configured sounds into the audio driver to avoid buffer crackle or stutter."""
        view = self.view
        if view.audio is None or view.config.audio is None:
            return

        preload_list: list[Path] = []
        if view.config.audio.preload_sounds:
            for snd in view.config.audio.preload_sounds:
                preload_list.append(view._resolve_audio_path(path_str=snd))

        if view.config.audio.ui_click_sound:
            preload_list.append(view._resolve_audio_path(path_str=view.config.audio.ui_click_sound))

        if view.config.audio.puzzle_solved_sound:
            preload_list.append(view._resolve_audio_path(path_str=view.config.audio.puzzle_solved_sound))

        if view.config.audio.action_failed_sound:
            preload_list.append(view._resolve_audio_path(path_str=view.config.audio.action_failed_sound))

        if preload_list:
            view.audio.preload_sounds(file_paths=preload_list)

    def apply_scene_audio(self, *, scene: SceneModel) -> None:
        """Start or crossfade music and ambience configured for the active scene.

        Args:
            scene: The SceneModel containing audio configurations.
        """
        view = self.view
        if view.audio is None:
            return

        # 1. Music (Declarative audio.music or legacy bgm)
        music_config = scene.audio.music if scene.audio is not None else None
        if music_config:
            if isinstance(music_config, str):
                music_path = view._resolve_audio_path(path_str=music_config)
                view.audio.play_music(file_path=music_path, loop=True, crossfade_sec=1.0)
            else:
                music_path = view._resolve_audio_path(path_str=music_config.file)
                view.audio.play_music(
                    file_path=music_path,
                    loop=music_config.loop,
                    volume=music_config.volume,
                    fade_in_sec=music_config.fade_in_sec,
                    crossfade_sec=max(music_config.fade_in_sec, 1.0),
                )
        elif scene.bgm:
            music_path = view._resolve_audio_path(path_str=scene.bgm)
            view.audio.play_music(file_path=music_path, loop=True, crossfade_sec=1.0)
        else:
            view.audio.stop_music(fade_out_sec=1.0)

        # 2. Ambience
        ambience_config = scene.audio.ambience if scene.audio is not None else None
        if ambience_config:
            if isinstance(ambience_config, str):
                amb_path = view._resolve_audio_path(path_str=ambience_config)
                view.audio.play_ambience(file_path=amb_path, loop=True, fade_in_sec=1.0)
            else:
                amb_path = view._resolve_audio_path(path_str=ambience_config.file)
                view.audio.play_ambience(
                    file_path=amb_path,
                    loop=ambience_config.loop,
                    volume=ambience_config.volume,
                    fade_in_sec=ambience_config.fade_in_sec,
                )
        else:
            view.audio.stop_ambience(fade_out_sec=1.0)

        # 3. Declarative Positional Emitters
        view.audio.clear_emitters()
        emitters_config = scene.audio.emitters if scene.audio is not None else []
        for em in emitters_config:
            resolved_file = str(view._resolve_audio_path(path_str=em.file))
            em_resolved = em.model_copy(update={"file": resolved_file})
            view.audio.register_emitter(emitter=em_resolved)

    def update_positional_emitters(self) -> None:
        """Update spatial audio emitters based on listener and camera center."""
        view = self.view
        if view.audio is None:
            return

        cam_center_x = (
            view.camera_controller.get_position().x
            if view.camera_controller is not None
            else (view.virtual_width / 2.0)
        )
        entity_positions = self.resolve_entity_positions()

        view.audio.update_emitters(
            listener_position=view.player.position,
            camera_center_x=cam_center_x,
            half_viewport_width=view.virtual_width / 2.0,
            entity_positions=entity_positions,
        )

    def resolve_entity_positions(self) -> dict[str, Point]:
        """Collect current real-time world positions of active scenery drawings and registered entities.

        Returns:
            Dictionary mapping drawing or entity IDs to their current Point positions.
        """
        view = self.view
        positions: dict[str, Point] = {}

        if view.scene_section is not None:
            for model, renderer in view.scene_section._scenery_renderers:
                drawing_id = model.id
                pos = renderer.position
                if drawing_id and pos is not None:
                    positions[drawing_id] = pos

        if view.scene_manager is not None:
            for eid, ent in view.scene_manager.entities.items():
                pos = ent.position
                if pos is not None:
                    positions[eid] = pos

        return positions
