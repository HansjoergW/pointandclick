"""End-to-End test for UC-FW-002: Game Developer SDK bootstrap and EventBus hook."""

from __future__ import annotations

import pytest
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver

from pacframework.core.events import SceneChangedEvent


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-002")
def test_sdk_bootstrap_and_event_bus_hook(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-002: Game Developer scaffolds config, subscribes to EventBus, boots view, and transitions scenes.

    Steps:
    1. Scaffold synthetic PACGameConfig with starting scene and initial item.
    2. Subscribe custom handler to SceneChangedEvent on injected EventBus.
    3. Boot PACGameplayView via GameContextBuilder & GameEnvironmentBuilder.
    4. Transition to scene_secondary and verify subscriber receives SceneChangedEvent; then unsubscribe.
    """
    driver = bootstrap_driver
    received_scenes: list[str] = []

    driver.step("Step 1: Scaffold synthetic PACGameConfig with starting_scene and initial item")
    driver.scaffold_game_config(starting_scene="scene_primary", initial_items=["key_secondary"])

    driver.step("Step 2: Subscribe custom SceneChangedEvent handler on injected EventBus")
    unsubscribe = driver.subscribe_event(
        event_type=SceneChangedEvent,
        handler=lambda evt: received_scenes.append(evt.new_scene_id),
    )

    driver.step("Step 3: Boot runtime via GameContextBuilder and GameEnvironmentBuilder")
    driver.boot_runtime()
    assert driver.current_scene_id == "scene_primary"
    assert "key_secondary" in driver.inventory_items
    assert "scene_primary" in received_scenes

    driver.step("Step 4: Transition to scene_secondary and verify EventBus dispatch and unsubscribe")
    driver.transition_to_scene(scene_id="scene_secondary")
    assert driver.current_scene_id == "scene_secondary"
    assert received_scenes[-1] == "scene_secondary"

    count_before = len(received_scenes)
    unsubscribe()
    driver.transition_to_scene(scene_id="scene_primary")
    assert driver.current_scene_id == "scene_primary"
    assert len(received_scenes) == count_before
