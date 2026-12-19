"""Unit tests for EventBus publish/subscribe registry."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events import (
    SceneChangedEvent,
    SceneChangeRequestedEvent,
)
from pacframework.core.events.bus import EventBus


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-006", hash="e6ab5")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-006-C-001", hash="f2265")
def test_event_bus_subscribe_and_publish() -> None:
    bus = EventBus()
    received: list[SceneChangeRequestedEvent] = []

    def on_scene_change(event: SceneChangeRequestedEvent) -> None:
        received.append(event)

    unsubscribe = bus.subscribe(event_type=SceneChangeRequestedEvent, handler=on_scene_change)
    evt = SceneChangeRequestedEvent(target_scene="room_alley")
    bus.publish(event=evt)

    assert len(received) == 1
    assert received[0].target_scene == "room_alley"

    # Test unsubscribe callback
    unsubscribe()
    bus.publish(event=SceneChangeRequestedEvent(target_scene="room_street"))
    assert len(received) == 1


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-006-C-002", hash="6f7bf")
def test_event_bus_priority_ordering() -> None:
    bus = EventBus()
    order: list[str] = []

    bus.subscribe(event_type=SceneChangedEvent, handler=lambda e: order.append("normal"), priority=0)
    bus.subscribe(event_type=SceneChangedEvent, handler=lambda e: order.append("high"), priority=10)
    bus.subscribe(event_type=SceneChangedEvent, handler=lambda e: order.append("low"), priority=-5)
    bus.subscribe(event_type=SceneChangedEvent, handler=lambda e: order.append("normal_2"), priority=0)

    bus.publish(event=SceneChangedEvent(old_scene_id=None, new_scene_id="main", scene=MagicMock()))
    assert order == ["high", "normal", "normal_2", "low"]


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-006-C-003", hash="b67ae")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-006-C-004", hash="616a3")
def test_event_bus_polymorphic_dispatch() -> None:
    bus = EventBus()
    caught_base: list[object] = []

    class BaseEvent:
        pass

    class DerivedEvent(BaseEvent):
        pass

    bus.subscribe(event_type=BaseEvent, handler=lambda e: caught_base.append(e))
    bus.subscribe(event_type=DerivedEvent, handler=lambda e: caught_base.append("derived_specific"))

    evt = DerivedEvent()
    bus.publish(event=evt)

    assert len(caught_base) == 2


def test_event_bus_unsubscribe_method() -> None:
    bus = EventBus()
    calls = 0

    def handler(evt: object) -> None:
        nonlocal calls
        calls += 1

    bus.subscribe(event_type=SceneChangedEvent, handler=handler)
    bus.publish(event=SceneChangedEvent(old_scene_id=None, new_scene_id="s1", scene=MagicMock()))
    assert calls == 1

    res = bus.unsubscribe(event_type=SceneChangedEvent, handler=handler)
    assert res is True
    bus.publish(event=SceneChangedEvent(old_scene_id=None, new_scene_id="s2", scene=MagicMock()))
    assert calls == 1

    # Unsubscribing non-existent returns False
    assert bus.unsubscribe(event_type=SceneChangedEvent, handler=handler) is False


def test_event_bus_handler_exception_isolation() -> None:
    bus = EventBus()
    order: list[str] = []

    def failing_handler(evt: SceneChangedEvent) -> None:
        raise ValueError("Boom")

    def succeeding_handler(evt: SceneChangedEvent) -> None:
        order.append("success")

    bus.subscribe(event_type=SceneChangedEvent, handler=failing_handler, priority=10)
    bus.subscribe(event_type=SceneChangedEvent, handler=succeeding_handler, priority=5)

    # Should not re-raise or prevent succeeding_handler
    bus.publish(event=SceneChangedEvent(old_scene_id=None, new_scene_id="s1", scene=MagicMock()))
    assert order == ["success"]
