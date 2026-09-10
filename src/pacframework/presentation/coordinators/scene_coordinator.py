"""Coordinator for scene navigation, entrances, camera bounds and initial cutscenes."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from pacframework.core.events.bus import EventBus
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.presentation.events import (
    SceneChangedEvent,
    SceneChangeRequestedEvent,
)

if TYPE_CHECKING:
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class SceneTransitionCoordinator:
    """Orchestrates scene loading, player placement, camera bounds and scene start cutscenes."""

    def __init__(self, *, view: PACGameplayView, event_bus: EventBus | None = None) -> None:
        """Initialize SceneTransitionCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: Optional EventBus for decoupled pub/sub.
        """
        self.view = view
        self.event_bus = event_bus
        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=SceneChangeRequestedEvent,
                handler=self._handle_scene_change_request,
            )

    def _handle_scene_change_request(self, *, event: SceneChangeRequestedEvent) -> None:
        """Handle incoming SceneChangeRequestedEvent from EventBus."""
        self.change_scene(target_scene=event.target_scene, player_pos=event.player_pos)

    def _resolve_spawn_position(
        self,
        *,
        scene: Any,
        previous_scene: str | None,
        player_pos: Point | None,
    ) -> None:
        """Resolve and set the player's spawn position and facing direction."""
        view = self.view
        if player_pos is not None:
            view.player.set_position(position=player_pos)
            return

        if previous_scene and scene.player.entrances and previous_scene in scene.player.entrances:
            entrance = scene.player.entrances[previous_scene]
            if entrance:
                view.player.set_position(position=entrance.position)
                if entrance.direction:
                    view.player.current_direction = entrance.direction
                return

        if scene.player.start_point:
            view.player.set_position(position=scene.player.start_point)
        else:
            default_pos = Point.model_validate(view.config.player_start_position)
            view.player.set_position(position=default_pos)

    def _configure_camera_bounds_and_target(self, *, scene: Any) -> None:
        """Configure camera boundaries, snapping and tracking target for active scene."""
        view = self.view
        if not (hasattr(view, "camera_controller") and view.camera_controller):
            return

        if scene.scenery.world_bounds:
            world_size = Dimension(
                width=float(scene.scenery.world_bounds.width),
                height=float(scene.scenery.world_bounds.height),
            )
        else:
            world_size = Dimension(width=float(view.virtual_width), height=float(view.virtual_height))

        view.camera_controller.set_bounds(world_size=world_size)
        view.camera_controller.snap_to(position=view.player.position)
        view.camera_controller.set_target(target=view.player)
        cam_pos = view.camera_controller.get_position()
        if view.world_camera is not None:
            view.world_camera.position = (cam_pos.x, cam_pos.y)

    def change_scene(self, *, target_scene: str, player_pos: Point | None = None) -> None:
        """Switch active scene and set player spawn position based on exit/entrance point.

        Args:
            target_scene: Target scene ID to load.
            player_pos: Optional explicit player spawn position override.
        """
        view = self.view
        previous_scene = view.scene_manager.current_scene.id if view.scene_manager.current_scene else None

        scene = view.scene_manager.load_scene(scene_id=target_scene)
        view.player.perspective_scaling = scene.player.perspective_scaling
        view.player.waypoints.clear()
        view.player.on_arrival = None
        view.scene_manager.register_entity(entity_id="player", entity=view.player)
        view.scene_section._cached_scene_id = None
        view.scene_section._update_scene_assets()

        self._resolve_spawn_position(
            scene=scene,
            previous_scene=previous_scene,
            player_pos=player_pos,
        )
        self._configure_camera_bounds_and_target(scene=scene)

        # Trigger scene audio tracks
        view.audio_coordinator.apply_scene_audio(scene=scene)

        # Check for initial cutscene
        if scene and scene.initial_cutscene and scene.initial_cutscene in scene.cutscenes:
            view.cutscene_runner.start_cutscene(
                cutscene_id=scene.initial_cutscene, steps=scene.cutscenes[scene.initial_cutscene]
            )

        logger.info(
            "Changed scene from '%s' to '%s'. Player at: %s",
            previous_scene,
            target_scene,
            view.player.position,
        )

        if self.event_bus is not None:
            self.event_bus.publish(
                event=SceneChangedEvent(
                    old_scene_id=previous_scene,
                    new_scene_id=target_scene,
                )
            )
