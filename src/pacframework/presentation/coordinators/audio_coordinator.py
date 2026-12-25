"""Coordinator for gameplay audio tracks, crossfading, preloading and spatial audio emitters."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from pacframework.core.audio.models import AudioBus
from pacframework.core.events import PauseStateChangedEvent, SceneChangedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacframework.core.context import GameContext
    from pacframework.core.scene.models import SceneModel
    from pacframework.presentation.camera_controller import CameraControllerProtocol

logger = logging.getLogger(__name__)


class GameplayAudioCoordinator:
    """Orchestrates scene music, ambience loops, sfx preloading and real-time spatial emitters."""

    def __init__(
        self,
        *,
        context: GameContext,
        event_bus: EventBus,
        camera_controller: CameraControllerProtocol,
        drawing_position_provider: Callable[[], dict[str, Point]],
    ) -> None:
        """Initialize GameplayAudioCoordinator.

        Args:
            context: GameContext holding audio, player, scene_manager and config subsystems.
            event_bus: EventBus for decoupled pub/sub.
            camera_controller: CameraControllerProtocol for camera center tracking.
            drawing_position_provider: Callable returning active scenery drawing positions.
        """
        self.context = context
        self.event_bus = event_bus
        self.camera_controller = camera_controller
        self.drawing_position_provider = drawing_position_provider
        self.audio = context.audio
        self.config = context.config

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
        self.audio.set_channel_muted(bus=AudioBus.MASTER, muted=event.is_paused)

    def _handle_scene_changed(self, *, event: SceneChangedEvent) -> None:
        """Apply scene audio settings when a scene changes."""
        self.apply_scene_audio(scene=event.scene)

    def preload_audio(self) -> None:
        """Preload configured sounds into the audio driver to avoid buffer crackle or stutter."""
        if self.config.audio is None:
            return

        preload_list: list[Path] = []
        if self.config.audio.preload_sounds:
            for snd in self.config.audio.preload_sounds:
                preload_list.append(self.config.resolve_asset_path(path_str=snd))

        if self.config.audio.ui_click_sound:
            preload_list.append(self.config.resolve_asset_path(path_str=self.config.audio.ui_click_sound))

        if self.config.audio.puzzle_solved_sound:
            preload_list.append(self.config.resolve_asset_path(path_str=self.config.audio.puzzle_solved_sound))

        if self.config.audio.action_failed_sound:
            preload_list.append(self.config.resolve_asset_path(path_str=self.config.audio.action_failed_sound))

        if preload_list:
            self.audio.preload_sounds(file_paths=preload_list)

    def apply_scene_audio(self, *, scene: SceneModel) -> None:
        """Start or crossfade music and ambience configured for the active scene.

        Args:
            scene: The SceneModel containing audio configurations.
        """
        bundle_dir = self.context.scene_manager.current_scene_bundle_dir

        # 1. Music (Declarative audio.music or legacy bgm)
        music_config = scene.audio.music if scene.audio is not None else None
        if music_config:
            if isinstance(music_config, str):
                music_path = self.config.resolve_scene_asset_path(
                    asset_path=music_config,
                    scene_bundle_dir=bundle_dir,
                )
                self.audio.play_music(file_path=music_path, loop=True, crossfade_sec=1.0)
            else:
                music_path = self.config.resolve_scene_asset_path(
                    asset_path=music_config.file,
                    scene_bundle_dir=bundle_dir,
                )
                self.audio.play_music(
                    file_path=music_path,
                    loop=music_config.loop,
                    volume=music_config.volume,
                    fade_in_sec=music_config.fade_in_sec,
                    crossfade_sec=max(music_config.fade_in_sec, 1.0),
                )
        elif scene.bgm:
            music_path = self.config.resolve_scene_asset_path(
                asset_path=scene.bgm,
                scene_bundle_dir=bundle_dir,
            )
            self.audio.play_music(file_path=music_path, loop=True, crossfade_sec=1.0)
        else:
            self.audio.stop_music(fade_out_sec=1.0)

        # 2. Ambience
        ambience_config = scene.audio.ambience if scene.audio is not None else None
        if ambience_config:
            if isinstance(ambience_config, str):
                amb_path = self.config.resolve_scene_asset_path(
                    asset_path=ambience_config,
                    scene_bundle_dir=bundle_dir,
                )
                self.audio.play_ambience(file_path=amb_path, loop=True, fade_in_sec=1.0)
            else:
                amb_path = self.config.resolve_scene_asset_path(
                    asset_path=ambience_config.file,
                    scene_bundle_dir=bundle_dir,
                )
                self.audio.play_ambience(
                    file_path=amb_path,
                    loop=ambience_config.loop,
                    volume=ambience_config.volume,
                    fade_in_sec=ambience_config.fade_in_sec,
                )
        else:
            self.audio.stop_ambience(fade_out_sec=1.0)

        # 3. Declarative Positional Emitters
        self.audio.clear_emitters()
        emitters_config = scene.audio.emitters if scene.audio is not None else []
        for em in emitters_config:
            resolved_file = str(
                self.config.resolve_scene_asset_path(
                    asset_path=em.file,
                    scene_bundle_dir=bundle_dir,
                )
            )
            em_resolved = em.model_copy(update={"file": resolved_file})
            self.audio.register_emitter(emitter=em_resolved)

    def update_positional_emitters(self) -> None:
        """Update spatial audio emitters based on listener and camera center."""
        cam_center_x = (
            self.camera_controller.get_position().x
            if self.camera_controller is not None
            else (self.config.virtual_width / 2.0)
        )
        entity_positions: dict[str, Point] = {}
        for eid, ent in self.context.scene_manager.entities.items():
            if ent.position is not None:
                entity_positions[eid] = ent.position

        drawing_positions = self.drawing_position_provider()
        entity_positions.update(drawing_positions)

        self.audio.update_emitters(
            listener_position=self.context.player.position,
            camera_center_x=cam_center_x,
            half_viewport_width=self.config.virtual_width / 2.0,
            entity_positions=entity_positions,
        )
