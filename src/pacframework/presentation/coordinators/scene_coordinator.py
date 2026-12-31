"""Coordinator for scene navigation, entrances, camera bounds and initial cutscenes."""

import logging

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.events import (
    SceneChangedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.core.events.bus import EventBus
from pacframework.core.narrative.cutscene_runner import CutsceneRunner
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.drawings import resolve_perspective_scaling
from pacframework.core.scene.entities import PlayerCharacterEntity
from pacframework.core.scene.models import SceneModel
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.presentation.camera_controller import CameraController
from pacframework.presentation.coordinators.viewport_coordinator import GameplayViewportCoordinator
from pacframework.rendering.animation.manifest import ManifestSpriteSheet
from pacframework.rendering.animation.models import resolve_sprite_visuals

logger = logging.getLogger(__name__)


class SceneTransitionCoordinator:
    """Orchestrates scene loading, player placement, camera bounds and scene start cutscenes."""

    def __init__(
        self,
        *,
        scene_manager: SceneManager,
        player: PlayerCharacterEntity,
        camera_controller: CameraController | None,
        viewport_coordinator: GameplayViewportCoordinator,
        cutscene_runner: CutsceneRunner,
        config: PACGameConfig,
        event_bus: EventBus,
    ) -> None:
        """Initialize SceneTransitionCoordinator.

        Args:
            scene_manager: SceneManager handling scene definitions and entity registries.
            player: Active player entity.
            camera_controller: CameraController for viewport tracking and bounds clamping.
            viewport_coordinator: Viewport coordinator for camera reference and virtual dimensions.
            cutscene_runner: Runner handling scene-start cutscenes.
            config: Engine configuration for fallback spawn positions.
            event_bus: EventBus for decoupled pub/sub.
        """
        self.scene_manager = scene_manager
        self.player = player
        self.camera_controller = camera_controller
        self.viewport_coordinator = viewport_coordinator
        self.cutscene_runner = cutscene_runner
        self.config = config
        self.event_bus = event_bus

        self.event_bus.subscribe(
            event_type=SceneChangeRequestedEvent,
            handler=self._handle_scene_change_request,
        )

    def _handle_scene_change_request(self, *, event: SceneChangeRequestedEvent) -> None:
        """Handle incoming SceneChangeRequestedEvent from EventBus."""
        if not self.config.gameplay.allow_scene_transitions and self.scene_manager.current_scene is not None:
            logger.info("Scene transition to '%s' ignored (allow_scene_transitions=False).", event.target_scene)
            return
        self.change_scene(target_scene=event.target_scene, player_pos=event.player_pos)

    def _resolve_spawn_position(
        self,
        *,
        scene: SceneModel,
        previous_scene: str | None,
        player_pos: Point | None,
    ) -> None:
        """Resolve and set the player's spawn position and facing direction."""
        if player_pos is not None:
            self.player.set_position(position=player_pos)
            return

        if previous_scene and scene.player.entrances and previous_scene in scene.player.entrances:
            entrance = scene.player.entrances[previous_scene]
            if entrance:
                self.player.set_position(position=entrance.position.to_point())
                if entrance.direction:
                    self.player.current_direction = entrance.direction
                return

        if scene.player.start_point:
            self.player.set_position(position=scene.player.start_point.to_point())
        else:
            default_pos = Point.model_validate(self.config.player_start_position)
            self.player.set_position(position=default_pos)

    def _configure_camera_bounds_and_target(self, *, scene: SceneModel) -> None:
        """Configure camera boundaries, snapping and tracking target for active scene."""
        if self.camera_controller is None:
            return

        if scene.scenery.world_bounds:
            world_size = Dimension(
                width=float(scene.scenery.world_bounds.width),
                height=float(scene.scenery.world_bounds.height),
            )
        else:
            world_size = Dimension(
                width=float(self.viewport_coordinator.virtual_width),
                height=float(self.viewport_coordinator.virtual_height),
            )

        self.camera_controller.set_bounds(world_size=world_size)
        self.camera_controller.snap_to(position=self.player.position)
        self.camera_controller.set_target(target=self.player)
        cam_pos = self.camera_controller.get_position()
        if self.viewport_coordinator.world_camera is not None:
            self.viewport_coordinator.world_camera.position = (cam_pos.x, cam_pos.y)

    def change_scene(self, *, target_scene: str, player_pos: Point | None = None) -> None:
        """Switch active scene and set player spawn position based on exit/entrance point.

        Args:
            target_scene: Target scene ID to load.
            player_pos: Optional explicit player spawn position override.
        """
        previous_scene = self.scene_manager.current_scene.id if self.scene_manager.current_scene else None

        if previous_scene is None and self.config.gameplay.scene_file_override is not None:
            scene = self.scene_manager.load_scene_from_file(
                path=self.config.gameplay.scene_file_override,
                bundle_dir=self.config.gameplay.scene_bundle_dir,
            )
        else:
            scene = self.scene_manager.load_scene(scene_id=target_scene)
        self.player.perspective_scaling = resolve_perspective_scaling(
            entity_scaling=scene.player.perspective_scaling,
            is_inheriting_scene_scaling=scene.player.is_inheriting_perspective,
            scene_scaling=scene.scenery.perspective_scaling,
        )
        manifest_defaults = (
            self.player.animator.manifest_defaults if isinstance(self.player.animator, ManifestSpriteSheet) else None
        )
        resolved_visuals = resolve_sprite_visuals(
            draw_shadow=scene.player.draw_shadow,
            anchor_offset_y=scene.player.anchor_offset_y,
            elevation=scene.player.elevation,
            manifest_defaults=manifest_defaults,
        )
        self.player.draw_shadow = resolved_visuals.draw_shadow
        self.player.anchor_offset_y = float(resolved_visuals.anchor_offset_y)
        self.player.elevation = float(resolved_visuals.elevation)
        self.player.waypoints.clear()
        self.player.on_arrival = None
        self.scene_manager.register_entity(entity_id="player", entity=self.player)

        self._resolve_spawn_position(
            scene=scene,
            previous_scene=previous_scene,
            player_pos=player_pos,
        )
        self._configure_camera_bounds_and_target(scene=scene)

        # Check for initial cutscene
        if scene and scene.initial_cutscene and scene.initial_cutscene in scene.cutscenes:
            self.cutscene_runner.start_cutscene(
                cutscene_id=scene.initial_cutscene, steps=scene.cutscenes[scene.initial_cutscene]
            )

        logger.info(
            "Changed scene from '%s' to '%s'. Player at: %s",
            previous_scene,
            target_scene,
            self.player.position,
        )

        self.event_bus.publish(
            event=SceneChangedEvent(
                old_scene_id=previous_scene,
                new_scene_id=target_scene,
                scene=scene,
            )
        )
