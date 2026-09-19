"""Scene navigation commands for presentation layer."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacframework.core.navigation.geometry import Point
    from pacframework.presentation.commands.base import CommandContext


class ChangeSceneCommand:
    """Command to trigger a transition to a target scene."""

    def __init__(self, *, target_scene: str, player_pos: Point | None = None) -> None:
        """Initialize ChangeSceneCommand.

        Args:
            target_scene: Identifier of the target scene to load.
            player_pos: Optional explicit coordinate to spawn player at.
        """
        self.target_scene = target_scene
        self.player_pos = player_pos

    def execute(self, *, context: CommandContext) -> None:
        """Execute scene change via event bus.

        Args:
            context: Command execution context.
        """
        from pacframework.core.events import SceneChangeRequestedEvent

        context.event_bus.publish(
            event=SceneChangeRequestedEvent(
                target_scene=self.target_scene,
                player_pos=self.player_pos,
            )
        )
