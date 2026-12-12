"""End-to-End test for UC-FW-002: Game Developer SDK bootstrap, fluent builder, and EventBus priority hooks."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver

from pacframework.core.events import SceneChangedEvent


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-002")
def test_sdk_bootstrap_and_event_bus_hook(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-002: Fluent SDK boot, EventBus descending priority & FIFO tie-breaking, and unsubscribe."""
    driver = bootstrap_driver
    dispatch_order: list[str] = []
    received_scenes: list[str] = []

    driver.step("Step 1: Scaffold synthetic PACGameConfig with starting_scene and initial item")
    driver.scaffold_game_config(starting_scene="scene_primary", initial_items=["key_secondary"])

    driver.step("Step 2: Subscribe SceneChangedEvent handlers at priorities 10, 50, and 50 (tie-break)")
    driver.subscribe_event(
        event_type=SceneChangedEvent,
        handler=lambda evt: dispatch_order.append(f"low:{evt.new_scene_id}"),
        priority=10,
    )

    def _on_high1(evt: SceneChangedEvent) -> None:
        dispatch_order.append(f"high1:{evt.new_scene_id}")
        received_scenes.append(evt.new_scene_id)

    unsub_high_1 = driver.subscribe_event(
        event_type=SceneChangedEvent,
        handler=_on_high1,
        priority=50,
    )
    driver.subscribe_event(
        event_type=SceneChangedEvent,
        handler=lambda evt: dispatch_order.append(f"high2:{evt.new_scene_id}"),
        priority=50,
    )

    driver.step("Step 3: Boot runtime via fluent GameEnvironmentBuilder(config=..., context=...).build()")
    driver.boot_runtime(use_fluent_builder=True)
    assert driver.current_scene_id == "scene_primary"
    assert "key_secondary" in driver.inventory_items
    assert dispatch_order[:3] == ["high1:scene_primary", "high2:scene_primary", "low:scene_primary"]

    driver.step("Step 4: Transition to scene_secondary and verify priority dispatch and unsubscribe")
    dispatch_order.clear()
    driver.transition_to_scene(scene_id="scene_secondary")
    assert driver.current_scene_id == "scene_secondary"
    assert dispatch_order == ["high1:scene_secondary", "high2:scene_secondary", "low:scene_secondary"]
    assert received_scenes[-1] == "scene_secondary"

    count_before = len(received_scenes)
    unsub_high_1()
    driver.transition_to_scene(scene_id="scene_primary")
    assert driver.current_scene_id == "scene_primary"
    assert len(received_scenes) == count_before
