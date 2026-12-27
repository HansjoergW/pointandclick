"""Coordinator for hotspot action resolution, fallback dialogs and registry dispatching."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pacframework.core.events import (
    ClearSelectedItemRequestedEvent,
    EventBus,
    HotspotClickedEvent,
    HotspotInteractedEvent,
    ItemCombinedEvent,
    TriggerDialogRequestedEvent,
)

if TYPE_CHECKING:
    from pacframework.core.context import GameContext
    from pacframework.core.scene.models import HotspotModel

logger = logging.getLogger(__name__)


class InteractionCoordinator:
    """Orchestrates player-hotspot interactions, item applications and action execution."""

    def __init__(self, *, context: GameContext, event_bus: EventBus) -> None:
        """Initialize InteractionCoordinator.

        Args:
            context: The GameContext holding core subsystems.
            event_bus: EventBus for decoupled pub/sub.
        """
        self.context = context
        self.event_bus = event_bus

        self.event_bus.subscribe(
            event_type=HotspotClickedEvent,
            handler=self._handle_hotspot_clicked,
        )
        self.event_bus.subscribe(
            event_type=ItemCombinedEvent,
            handler=self._handle_item_combined,
        )

    def _handle_hotspot_clicked(self, *, event: HotspotClickedEvent) -> None:
        """Handle incoming HotspotClickedEvent from EventBus."""
        self.handle_hotspot_action(hotspot=event.hotspot, selected_item_id=event.selected_item_id)

    def _handle_item_combined(self, *, event: ItemCombinedEvent) -> None:
        """Handle incoming ItemCombinedEvent from EventBus."""
        self.handle_item_combination(
            source_item_id=event.source_item_id,
            target_item_id=event.target_item_id,
        )

    def _play_action_failed_sound(self) -> None:
        """Play the configured action_failed_sound SFX if audio and sound path are available."""
        if (
            self.context.audio is not None
            and self.context.config.audio is not None
            and self.context.config.audio.action_failed_sound
        ):
            sound_path = self.context.config.resolve_asset_path(path_str=self.context.config.audio.action_failed_sound)
            self.context.audio.play_sfx(file_path=sound_path)

    def resolve_hotspot_action_payload(
        self,
        *,
        hotspot: HotspotModel,
        selected_item_id: str | None = None,
    ) -> str | None:
        """Resolve the action payload string from a hotspot definition based on selection context.

        Args:
            hotspot: Target HotspotModel.
            selected_item_id: Optional ID of the currently selected inventory item.

        Returns:
            Resolved payload string or None if unhandled/fallback triggered.
        """
        actions = hotspot.actions
        speaker_name = hotspot.name

        def _clear_item_selection() -> None:
            self.event_bus.publish(event=ClearSelectedItemRequestedEvent())

        if selected_item_id:
            clean_item_id = selected_item_id.replace(".", "_")
            candidates = [
                f"use_item_{selected_item_id}",
                f"use_{selected_item_id}",
                f"use_item_{clean_item_id}",
                f"use_{clean_item_id}",
            ]
            matched_key = next((k for k in candidates if k in actions), None)
            if matched_key is not None:
                payload = str(actions[matched_key])
            else:
                _clear_item_selection()
                self._play_action_failed_sound()
                self.event_bus.publish(
                    event=TriggerDialogRequestedEvent(
                        dialog_payload=self.context.config.fallback_use_item_payload,
                        speaker_name=speaker_name,
                    )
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
        logger.info("Executing hotspot action payload: %s", action_payload)
        self.context.hotspot_action_registry.dispatch(
            action_payload=action_payload,
            context=self.context,
            speaker_name=speaker_name,
        )

    def handle_hotspot_action(self, *, hotspot: HotspotModel, selected_item_id: str | None = None) -> None:
        """Process and execute actions triggered by clicking a scene hotspot.

        Args:
            hotspot: HotspotModel payload.
            selected_item_id: Currently selected item ID, or None.
        """
        payload = self.resolve_hotspot_action_payload(hotspot=hotspot, selected_item_id=selected_item_id)
        if payload:
            self.execute_hotspot_action(action_payload=payload, speaker_name=hotspot.name)
            self.event_bus.publish(
                event=HotspotInteractedEvent(
                    hotspot_id=hotspot.id,
                    action_name=payload,
                )
            )

    def handle_item_combination(self, *, source_item_id: str, target_item_id: str) -> None:
        """Resolve and dispatch an inventory item-on-item combination attempt.

        Args:
            source_item_id: Currently selected item ID initiated for combining.
            target_item_id: Second inventory item ID clicked as target.
        """
        action = self.context.inventory.get_combination_action(
            item_a=source_item_id,
            item_b=target_item_id,
        )
        self.event_bus.publish(event=ClearSelectedItemRequestedEvent())
        if action is not None:
            self.execute_hotspot_action(action_payload=action, speaker_name=None)
            return

        self._play_action_failed_sound()
        fallback_payload = (
            self.context.config.fallback_combine_item_payload or self.context.config.fallback_use_item_payload
        )
        self.event_bus.publish(
            event=TriggerDialogRequestedEvent(
                dialog_payload=fallback_payload,
                speaker_name=None,
            )
        )
