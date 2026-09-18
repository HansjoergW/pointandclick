"""Coordinator for hotspot action resolution, fallback dialogs and registry dispatching."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    EventBus,
    HotspotInteractedEvent,
    TriggerDialogRequestedEvent,
)

if TYPE_CHECKING:
    from pacframework.core.scene.models import HotspotModel
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class InteractionCoordinator:
    """Orchestrates player-hotspot interactions, item applications and action execution."""

    def __init__(self, *, view: PACGameplayView, event_bus: EventBus | None = None) -> None:
        """Initialize InteractionCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: Optional EventBus for decoupled pub/sub.
        """
        self.view = view
        self.event_bus = event_bus

    def resolve_hotspot_action_payload(
        self,
        *,
        hotspot: HotspotModel,
        selected_item: str | None = None,
    ) -> str | None:
        """Resolve the action payload string from a hotspot definition based on selection context.

        Args:
            hotspot: Target HotspotModel.
            selected_item: Optional ID of the currently selected inventory item.

        Returns:
            Resolved payload string or None if unhandled/fallback triggered.
        """
        view = self.view
        actions = hotspot.actions
        speaker_name = hotspot.name

        def _clear_item_selection() -> None:
            if self.event_bus is not None:
                self.event_bus.publish(event=ClearSelectedItemRequestedEvent())

        if selected_item:
            use_key = f"use_item_{selected_item}"
            if use_key in actions:
                payload = str(actions[use_key])
            else:
                _clear_item_selection()
                if (
                    hasattr(view, "audio")
                    and view.audio
                    and hasattr(view.config, "audio")
                    and view.config.audio
                    and view.config.audio.action_failed_sound
                ):
                    sound_path = view._resolve_audio_path(path_str=view.config.audio.action_failed_sound)
                    view.audio.play_sfx(file_path=sound_path)
                if self.event_bus is not None:
                    self.event_bus.publish(
                        event=TriggerDialogRequestedEvent(
                            dialog_payload=view.config.fallback_use_item_payload,
                            speaker_name=speaker_name,
                        )
                    )
                elif hasattr(view, "narrative_coordinator"):
                    view.narrative_coordinator.trigger_dialog_or_knot(
                        dialog_payload=view.config.fallback_use_item_payload,
                        speaker_name=speaker_name,
                    )
                return None
            _clear_item_selection()
            return payload

        for key in ("talk", "use", "look", "walk"):
            if key in actions:
                return str(actions[key])

        if actions:
            return str(next(iter(actions.values())))
        return None

    def execute_hotspot_action(self, *, action_payload: str, speaker_name: str | None) -> None:
        """Dispatch resolved hotspot action to the registry.

        Args:
            action_payload: The command string or ink knot to execute.
            speaker_name: Name of the hotspot or speaker entity.
        """
        view = self.view
        logger.info("Executing hotspot action payload: %s", action_payload)
        context = getattr(view, "context", view)
        view.hotspot_action_registry.dispatch(
            action_payload=action_payload,
            context=context,
            speaker_name=speaker_name,
        )

    def handle_hotspot_action(self, *, hotspot: HotspotModel, selected_item: str | None = None) -> None:
        """Process and execute actions triggered by clicking a scene hotspot.

        Args:
            hotspot: HotspotModel payload.
            selected_item: Currently selected item ID, or None.
        """
        payload = self.resolve_hotspot_action_payload(hotspot=hotspot, selected_item=selected_item)
        if payload:
            self.execute_hotspot_action(action_payload=payload, speaker_name=hotspot.name)
            if self.event_bus is not None:
                self.event_bus.publish(
                    event=HotspotInteractedEvent(
                        hotspot_id=hotspot.id,
                        action_name=payload,
                    )
                )
