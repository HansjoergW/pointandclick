"""Coordinator for gameplay audio tracks, crossfading, preloading and spatial audio emitters."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from pacframework.core.audio.models import AudioBus
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point
from pacframework.presentation.events import PauseStateChangedEvent

if TYPE_CHECKING:
    from pathlib import Path

    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class GameplayAudioCoordinator:
    """Orchestrates scene music, ambience loops, sfx preloading and real-time spatial emitters."""

    def __init__(self, *, view: PACGameplayView, event_bus: EventBus | None = None) -> None:
        """Initialize GameplayAudioCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: Optional EventBus for decoupled pub/sub.
        """
        self.view = view
        self.event_bus = event_bus

        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=PauseStateChangedEvent,
                handler=self._handle_pause_state_changed,
            )

    def _handle_pause_state_changed(self, *, event: PauseStateChangedEvent) -> None:
        """Mute or unmute master audio bus upon pause state change."""
        view = self.view
        if hasattr(view, "audio") and view.audio:
            view.audio.set_channel_muted(bus=AudioBus.MASTER, muted=event.is_paused)

    def preload_audio(self) -> None:
        """Preload configured sounds into the audio driver to avoid buffer crackle or stutter."""
        view = self.view
        if not (hasattr(view, "audio") and view.audio and hasattr(view.config, "audio") and view.config.audio):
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

    def apply_scene_audio(self, *, scene: Any) -> None:
        """Start or crossfade music and ambience configured for the active scene.

        Args:
            scene: The SceneModel containing audio configurations.
        """
        view = self.view
        if not (hasattr(view, "audio") and view.audio and scene):
            return

        # 1. Music (Declarative audio.music or legacy bgm)
        music_config = getattr(scene.audio, "music", None) if getattr(scene, "audio", None) else None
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
        elif getattr(scene, "bgm", None):
            music_path = view._resolve_audio_path(path_str=scene.bgm)
            view.audio.play_music(file_path=music_path, loop=True, crossfade_sec=1.0)
        else:
            view.audio.stop_music(fade_out_sec=1.0)

        # 2. Ambience
        ambience_config = getattr(scene.audio, "ambience", None) if getattr(scene, "audio", None) else None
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
        emitters_config = getattr(scene.audio, "emitters", []) if getattr(scene, "audio", None) else []
        for em in emitters_config:
            resolved_file = str(view._resolve_audio_path(path_str=em.file))
            em_resolved = em.model_copy(update={"file": resolved_file})
            view.audio.register_emitter(emitter=em_resolved)

    def update_positional_emitters(self) -> None:
        """Update spatial audio emitters based on listener and camera center."""
        view = self.view
        if not (hasattr(view, "audio") and view.audio and hasattr(view, "player")):
            return

        cam_center_x = (
            view.camera_controller.get_position().x
            if hasattr(view, "camera_controller") and view.camera_controller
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

        if hasattr(view, "scene_section") and view.scene_section:
            for model, renderer in view.scene_section._scenery_renderers:
                drawing_id = getattr(model, "id", None)
                pos = getattr(renderer, "position", None)
                if drawing_id and pos is not None:
                    if isinstance(pos, Point):
                        positions[drawing_id] = pos
                    elif isinstance(pos, tuple | list) and len(pos) >= 2:
                        positions[drawing_id] = Point(x=float(pos[0]), y=float(pos[1]))

        if hasattr(view, "scene_manager") and view.scene_manager:
            for eid, ent in view.scene_manager.entities.items():
                pos = getattr(ent, "position", None)
                if pos is not None:
                    if isinstance(pos, Point):
                        positions[eid] = pos
                    elif isinstance(pos, tuple | list) and len(pos) >= 2:
                        positions[eid] = Point(x=float(pos[0]), y=float(pos[1]))

        return positions
