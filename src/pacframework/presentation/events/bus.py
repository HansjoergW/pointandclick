"""Synchronous, strongly-typed publish/subscribe event bus."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


EventHandlerType = Callable[..., None]


class EventBus:
    """Synchronous publish/subscribe event registry supporting typed event dispatch."""

    def __init__(self) -> None:
        """Initialize an empty EventBus."""
        # Mapping from event type to a list of tuples: (priority, insertion_order, handler)
        self._subscribers: dict[type[Any], list[tuple[int, int, EventHandlerType]]] = {}
        self._counter: int = 0

    def subscribe(
        self,
        *,
        event_type: type[T],
        handler: EventHandlerType,
        priority: int = 0,
    ) -> Callable[[], None]:
        """Register an event handler for a specific event class.

        Handlers with higher priority execute first. Handlers with equal priority
        execute in insertion order.

        Args:
            event_type: The event class to listen for.
            handler: Callable taking an instance of `event_type`.
            priority: Order priority (higher numbers run earlier, default 0).

        Returns:
            A parameterless callback to unsubscribe this handler.
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []

        self._counter += 1
        entry = (priority, self._counter, handler)  # type: ignore[arg-type]
        self._subscribers[event_type].append(entry)

        # Sort descending by priority, ascending by insertion order
        self._subscribers[event_type].sort(key=lambda x: (-x[0], x[1]))

        logger.debug(
            "Subscribed handler %s to event %s (priority=%d)",
            getattr(handler, "__name__", str(handler)),
            event_type.__name__,
            priority,
        )

        def unsubscribe() -> None:
            self.unsubscribe(event_type=event_type, handler=handler)

        return unsubscribe

    def unsubscribe(
        self,
        *,
        event_type: type[Any],
        handler: EventHandlerType,
    ) -> bool:
        """Remove a registered handler for an event type.

        Args:
            event_type: Event type previously registered.
            handler: The callable handler to remove.

        Returns:
            True if removed, False if not found.
        """
        if event_type not in self._subscribers:
            return False

        original_len = len(self._subscribers[event_type])
        self._subscribers[event_type] = [item for item in self._subscribers[event_type] if item[2] != handler]
        return len(self._subscribers[event_type]) < original_len

    def publish(self, *, event: object) -> None:
        """Synchronously deliver an event instance to all registered handlers.

        Dispatches to handlers registered for `type(event)` as well as any
        handlers registered for its superclasses.

        Args:
            event: Event instance to publish.
        """
        actual_type = type(event)
        executed_handlers: set[EventHandlerType] = set()

        # Collect applicable handlers across MRO
        applicable: list[tuple[int, int, EventHandlerType]] = []
        for registered_type, handlers in self._subscribers.items():
            if isinstance(event, registered_type):
                applicable.extend(handlers)

        # Re-sort all applicable handlers by priority descending, order ascending
        applicable.sort(key=lambda x: (-x[0], x[1]))

        logger.debug("Publishing event %s (%d candidate handlers)", actual_type.__name__, len(applicable))

        for _priority, _order, handler in applicable:
            if handler in executed_handlers:
                continue
            executed_handlers.add(handler)
            try:
                try:
                    handler(event=event)  # type: ignore[call-arg]
                except TypeError:
                    handler(event)
            except Exception:
                logger.exception(
                    "Error executing handler %s for event %s",
                    getattr(handler, "__name__", str(handler)),
                    actual_type.__name__,
                )
