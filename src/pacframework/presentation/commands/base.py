"""Base protocol, context and interfaces for presentation game commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from pacframework.core.events.bus import EventBus
    from pacframework.presentation.coordinators.audio_coordinator import GameplayAudioCoordinator
    from pacframework.presentation.coordinators.interaction_coordinator import InteractionCoordinator
    from pacframework.presentation.coordinators.narrative_coordinator import NarrativeCoordinator
    from pacframework.presentation.coordinators.save_load_coordinator import SaveLoadCoordinator
    from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator
    from pacframework.presentation.views.gameplay_view import PACGameplayView


class CommandContext:
    """Encapsulates references to the gameplay view, its coordinators and event bus.

    Provides a clean facade for commands to execute without exposing
    raw presentation internals to UI elements or input listeners.
    """

    def __init__(
        self,
        *,
        view: PACGameplayView,
        scene_coordinator: SceneTransitionCoordinator | None = None,
        audio_coordinator: GameplayAudioCoordinator | None = None,
        save_load_coordinator: SaveLoadCoordinator | None = None,
        interaction_coordinator: InteractionCoordinator | None = None,
        narrative_coordinator: NarrativeCoordinator | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        """Initialize CommandContext with view, coordinators and event bus.

        Args:
            view: The host PACGameplayView instance.
            scene_coordinator: Coordinator for scene navigation and entrance loading.
            audio_coordinator: Coordinator for spatial audio and scene soundscapes.
            save_load_coordinator: Coordinator for save/load operations and dialogs.
            interaction_coordinator: Coordinator for hotspot action dispatching.
            narrative_coordinator: Coordinator for dialogue knots and narrative event flow.
            event_bus: Central event bus for pub/sub decoupling.
        """
        self.view = view
        self.scene_coordinator = scene_coordinator
        self.audio_coordinator = audio_coordinator
        self.save_load_coordinator = save_load_coordinator
        self.interaction_coordinator = interaction_coordinator
        self.narrative_coordinator = narrative_coordinator
        self.event_bus = event_bus


class GameCommand(Protocol):
    """Protocol representing an executable presentation game command."""

    def execute(self, *, context: CommandContext) -> Any:
        """Execute the command within the given context.

        Args:
            context: Command execution context containing coordinators and view.

        Returns:
            Optional result of the command execution.
        """
        ...
