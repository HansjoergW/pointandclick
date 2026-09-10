"""Coordinator for narrative dialogue execution, Ink evaluation, and story event orchestration."""

from __future__ import annotations

import contextlib
import logging
from typing import TYPE_CHECKING

from pacframework.core.events.bus import EventBus
from pacframework.core.registries.ink_event import ink_event_registry as ink_event_registry_singleton
from pacframework.presentation.events import TriggerDialogRequestedEvent

if TYPE_CHECKING:
    from pacframework.presentation.ui.protocols import DialogUIProtocol
    from pacframework.presentation.views.gameplay_view import PACGameplayView

logger = logging.getLogger(__name__)


class NarrativeCoordinator:
    """Orchestrates dialogue knot evaluations, speaker localization, deferred events, and condition queries."""

    def __init__(
        self,
        *,
        view: PACGameplayView,
        event_bus: EventBus | None = None,
        dialog_ui: DialogUIProtocol | None = None,
    ) -> None:
        """Initialize NarrativeCoordinator.

        Args:
            view: The parent PACGameplayView instance.
            event_bus: Optional EventBus for decoupled pub/sub.
            dialog_ui: Optional direct DialogUIProtocol instance for dialogue display.
        """
        self.view = view
        self.event_bus = event_bus
        self.dialog_ui = dialog_ui

        if self.event_bus is not None:
            self.event_bus.subscribe(
                event_type=TriggerDialogRequestedEvent,
                handler=self._handle_trigger_dialog_request,
            )

    def _handle_trigger_dialog_request(self, *, event: TriggerDialogRequestedEvent) -> None:
        """Handle incoming TriggerDialogRequestedEvent from EventBus.

        Args:
            event: TriggerDialogRequestedEvent carrying dialog payload and optional speaker name.
        """
        self.trigger_dialog_or_knot(
            dialog_payload=event.dialog_payload,
            speaker_name=event.speaker_name,
        )

    def handle_ink_event(self, *, event_name: str, event_arg: str) -> None:
        """Dispatch Ink event to registered event handlers via view registry or singleton.

        Args:
            event_name: Name of the event dispatched from Ink (e.g. 'CHANGE_SCENE', 'PLAY_SOUND').
            event_arg: Parameter payload passed to the event handler.
        """
        view = self.view
        registry = getattr(view, "ink_event_registry", None) or ink_event_registry_singleton
        registry.dispatch(event_name=event_name, event_arg=event_arg, context=view)

    def evaluate_ink_dialog(self, *, knot_name: str, speaker_name: str | None = None) -> None:
        """Evaluate an Ink story knot, separating immediate and deferred events.

        Args:
            knot_name: Name of the Ink knot to evaluate.
            speaker_name: Optional pre-resolved speaker identifier.
        """
        view = self.view
        try:
            text_output, events = view.ink_runner.evaluate_knot(knot_name=knot_name)
            immediate_events: list[tuple[str, str]] = []
            deferred_events: list[tuple[str, str]] = []

            for event_name, event_arg in events:
                if event_name == "CHANGE_SCENE":
                    deferred_events.append((event_name, event_arg))
                else:
                    immediate_events.append((event_name, event_arg))

            # Process immediate events (audio, item additions, etc.)
            for event_name, event_arg in immediate_events:
                self.handle_ink_event(event_name=event_name, event_arg=event_arg)

            dialog_widget = self.dialog_ui or getattr(view, "dialog_ui", None)
            if text_output and text_output.strip():
                raw_text = text_output.strip()
                resolved_text = view.loc.t(key=raw_text, default=raw_text) if view.loc else raw_text

                def _on_dialog_advance() -> None:
                    for d_event_name, d_event_arg in deferred_events:
                        self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

                if dialog_widget is not None:
                    dialog_widget.show_dialog(text=resolved_text, speaker=speaker_name, on_advance=_on_dialog_advance)
                else:
                    _on_dialog_advance()
            else:
                for d_event_name, d_event_arg in deferred_events:
                    self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

        except Exception:
            logger.exception("Failed to evaluate knot '%s'", knot_name)

    def trigger_dialog_or_knot(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger dialogue box or Ink knot evaluation with speaker and text localization.

        Args:
            dialog_payload: Text or 'ink:<knot_name>' identifier.
            speaker_name: Optional name of the speaker.
        """
        view = self.view
        resolved_speaker = (
            view.loc.t(key=speaker_name, default=speaker_name) if view.loc and speaker_name else speaker_name
        )
        if dialog_payload.startswith("ink:"):
            self.evaluate_ink_dialog(knot_name=dialog_payload[4:], speaker_name=resolved_speaker)
        else:
            resolved_text = view.loc.t(key=dialog_payload, default=dialog_payload) if view.loc else dialog_payload
            dialog_widget = self.dialog_ui or getattr(view, "dialog_ui", None)
            if dialog_widget is not None:
                dialog_widget.show_dialog(text=resolved_text, speaker=resolved_speaker)

    def evaluate_condition_variable(self, *, var_name: str) -> bool:
        """Resolve condition variable against Ink story state or inventory fallback.

        Args:
            var_name: Name of the variable (e.g. 'has_ring', 'door_unlocked').

        Returns:
            Boolean state of the variable.
        """
        view = self.view
        if view.ink_runner and view.ink_runner.story:
            with contextlib.suppress(Exception):
                return bool(view.ink_runner.get_variable(var_name=var_name))

        if var_name.startswith("has_") and hasattr(view, "inventory") and view.inventory is not None:
            item_id = var_name[4:]
            return view.inventory.has_item(item_id=item_id)

        return False
