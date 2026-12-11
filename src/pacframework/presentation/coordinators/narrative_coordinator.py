"""Coordinator for narrative dialogue execution, Ink evaluation, and story event orchestration."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pacframework.core.events import GameLoadedEvent, TriggerDialogRequestedEvent
from pacframework.core.events.bus import EventBus
from pacframework.core.registries.ink_event import ink_event_registry as ink_event_registry_singleton

if TYPE_CHECKING:
    from pacframework.core.context import GameContext
    from pacframework.presentation.ui.protocols import DialogUIProtocol

logger = logging.getLogger(__name__)


class NarrativeCoordinator:
    """Orchestrates dialogue knot evaluations, speaker localization, deferred events, and condition queries."""

    def __init__(
        self,
        *,
        context: GameContext,
        event_bus: EventBus,
        dialog_ui: DialogUIProtocol,
    ) -> None:
        """Initialize NarrativeCoordinator.

        Args:
            context: GameContext holding core narrative and localization subsystems.
            event_bus: EventBus for decoupled pub/sub.
            dialog_ui: Direct DialogUIProtocol instance for dialogue display.
        """
        self.context = context
        self.event_bus = event_bus
        self.dialog_ui = dialog_ui

        self.event_bus.subscribe(
            event_type=TriggerDialogRequestedEvent,
            handler=self._handle_trigger_dialog_request,
        )
        self.event_bus.subscribe(
            event_type=GameLoadedEvent,
            handler=self._handle_game_loaded,
        )

    def _handle_game_loaded(self, *, event: GameLoadedEvent) -> None:
        """Handle incoming GameLoadedEvent to restore narrative Ink state.

        Args:
            event: GameLoadedEvent carrying loaded savegame state.
        """
        if event.state.ink_state and self.context.ink_runner and isinstance(event.state.ink_state, str):
            self.context.ink_runner.import_state(state=event.state.ink_state)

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
        registry = self.context.ink_event_registry or ink_event_registry_singleton
        registry.dispatch(event_name=event_name, event_arg=event_arg, context=self.context)

    def evaluate_ink_dialog(self, *, knot_name: str, speaker_name: str | None = None) -> None:
        """Evaluate an Ink story knot, separating immediate and deferred events.

        Args:
            knot_name: Name of the Ink knot to evaluate.
            speaker_name: Optional pre-resolved speaker identifier.
        """
        try:
            text_output, events = self.context.ink_runner.evaluate_knot(knot_name=knot_name)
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

            if text_output and text_output.strip():
                raw_text = text_output.strip()
                resolved_text = self.context.loc.t(key=raw_text, default=raw_text) if self.context.loc else raw_text

                def _on_dialog_advance() -> None:
                    for d_event_name, d_event_arg in deferred_events:
                        self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

                self.dialog_ui.show_dialog(text=resolved_text, speaker=speaker_name, on_advance=_on_dialog_advance)
            else:
                for d_event_name, d_event_arg in deferred_events:
                    self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

        except Exception:
            logger.exception("Failed to evaluate knot '%s'", knot_name)

    def choose_dialog_choice(self, *, index: int, speaker_name: str | None = None) -> None:
        """Select a pending Ink choice, dispatch emitted events, and display continuation text.

        Args:
            index: Zero-based choice index.
            speaker_name: Optional speaker label for continuation dialogue.
        """
        text_output, events = self.context.ink_runner.choose_choice(index=index)
        immediate_events: list[tuple[str, str]] = []
        deferred_events: list[tuple[str, str]] = []

        for event_name, event_arg in events:
            if event_name == "CHANGE_SCENE":
                deferred_events.append((event_name, event_arg))
            else:
                immediate_events.append((event_name, event_arg))

        for event_name, event_arg in immediate_events:
            self.handle_ink_event(event_name=event_name, event_arg=event_arg)

        if text_output and text_output.strip():
            raw_text = text_output.strip()
            resolved_text = self.context.loc.t(key=raw_text, default=raw_text) if self.context.loc else raw_text

            def _on_dialog_advance() -> None:
                for d_event_name, d_event_arg in deferred_events:
                    self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

            self.dialog_ui.show_dialog(text=resolved_text, speaker=speaker_name, on_advance=_on_dialog_advance)
        else:
            for d_event_name, d_event_arg in deferred_events:
                self.handle_ink_event(event_name=d_event_name, event_arg=d_event_arg)

    def trigger_dialog_or_knot(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger dialogue box or Ink knot evaluation with speaker and text localization.

        Args:
            dialog_payload: Text or 'ink:<knot_name>' identifier.
            speaker_name: Optional name of the speaker.
        """
        resolved_speaker = (
            self.context.loc.t(key=speaker_name, default=speaker_name)
            if self.context.loc and speaker_name
            else speaker_name
        )
        if dialog_payload.startswith("ink:"):
            self.evaluate_ink_dialog(knot_name=dialog_payload[4:], speaker_name=resolved_speaker)
        else:
            resolved_text = (
                self.context.loc.t(key=dialog_payload, default=dialog_payload) if self.context.loc else dialog_payload
            )
            self.dialog_ui.show_dialog(text=resolved_text, speaker=resolved_speaker)
