"""Unit tests for SceneTransitionCoordinator."""

from unittest.mock import MagicMock

import pytest

from pacframework.core.events.bus import EventBus
from pacframework.core.events.scene import SceneChangedEvent, SceneChangeRequestedEvent
from pacframework.core.navigation.geometry import Dimension, Point
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.presentation.coordinators.scene_coordinator import SceneTransitionCoordinator


@pytest.fixture
def coordinator_deps() -> dict[str, MagicMock]:
    mock_scene_manager = MagicMock()
    mock_player = MagicMock()
    mock_player.position = Point(x=100.0, y=100.0)
    mock_camera_controller = MagicMock()
    mock_viewport_coordinator = MagicMock()
    mock_viewport_coordinator.virtual_width = 800
    mock_viewport_coordinator.virtual_height = 600
    mock_viewport_coordinator.world_camera = MagicMock()
    mock_cutscene_runner = MagicMock()
    mock_config = MagicMock()
    mock_config.player_start_position = (100.0, 100.0)
    mock_config.gameplay.scene_file_override = None

    return {
        "scene_manager": mock_scene_manager,
        "player": mock_player,
        "camera_controller": mock_camera_controller,
        "viewport_coordinator": mock_viewport_coordinator,
        "cutscene_runner": mock_cutscene_runner,
        "config": mock_config,
    }


def test_scene_coordinator_change_scene_with_explicit_pos(coordinator_deps: dict[str, MagicMock]) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = Dimension(width=1600.0, height=600.0)
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None

    target_pos = Point(x=250.0, y=150.0)
    coord.change_scene(target_scene="wide_street", player_pos=target_pos)

    coordinator_deps["scene_manager"].load_scene.assert_called_once_with(scene_id="wide_street")
    coordinator_deps["player"].set_position.assert_called_with(position=target_pos)
    coordinator_deps["camera_controller"].set_bounds.assert_called_once_with(
        world_size=Dimension(width=1600.0, height=600.0)
    )
    coordinator_deps["camera_controller"].set_target.assert_called_once_with(target=coordinator_deps["player"])
    mock_bus.publish.assert_called_once_with(
        event=SceneChangedEvent(
            old_scene_id=None,
            new_scene_id="wide_street",
            scene=mock_scene,
        )
    )


@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-004", hash="0277e")
def test_scene_coordinator_triggers_initial_cutscene(coordinator_deps: dict[str, MagicMock]) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = "intro"
    mock_scene.cutscenes = {"intro": ["step1", "step2"]}
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene

    coord.change_scene(target_scene="intro_room")
    coordinator_deps["cutscene_runner"].start_cutscene.assert_called_once_with(
        cutscene_id="intro", steps=["step1", "step2"]
    )


def test_scene_coordinator_subscribes_to_scene_change_requested(coordinator_deps: dict[str, MagicMock]) -> None:
    event_bus = EventBus()
    _coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=event_bus,
    )
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None

    event_bus.publish(
        event=SceneChangeRequestedEvent(
            target_scene="courtyard",
            player_pos=Point(x=50.0, y=60.0),
        )
    )
    coordinator_deps["scene_manager"].load_scene.assert_called_once_with(scene_id="courtyard")


def test_scene_coordinator_loads_scene_file_override_on_initial_load(coordinator_deps: dict[str, MagicMock]) -> None:
    """Reproduce TASK-269: scene_file_override loads initial scene via full coordinator pipeline."""
    from pathlib import Path

    from pacframework.core.navigation.pixel_geometry import PixelPoint

    mock_bus = MagicMock(spec=EventBus)
    staged_path = Path("staged_room.yaml")
    coordinator_deps["config"].gameplay.scene_file_override = staged_path
    coordinator_deps["config"].gameplay.scene_bundle_dir = None
    coordinator_deps["scene_manager"].current_scene = None

    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )
    mock_scene = MagicMock()
    mock_scene.id = "staged_room"
    mock_scene.player.perspective_scaling = None
    mock_scene.player.start_point = PixelPoint(x=50, y=60)
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene_from_file.return_value = mock_scene

    coord.change_scene(target_scene="staged_room")

    coordinator_deps["scene_manager"].load_scene_from_file.assert_called_once_with(
        path=staged_path,
        bundle_dir=None,
    )
    coordinator_deps["scene_manager"].load_scene.assert_not_called()
    coordinator_deps["camera_controller"].set_bounds.assert_called_once()
    mock_bus.publish.assert_called_once_with(
        event=SceneChangedEvent(
            old_scene_id=None,
            new_scene_id="staged_room",
            scene=mock_scene,
        )
    )


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-004", hash="6b493")
def test_scene_coordinator_resolves_player_perspective_scaling(coordinator_deps: dict[str, MagicMock]) -> None:
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )
    scene_ps = PerspectiveScalingModel(y_near=100, scale_near=1.5, y_far=350, scale_far=0.7)
    custom_ps = PerspectiveScalingModel(y_near=80, scale_near=2.0, y_far=300, scale_far=0.8)

    # 1. Player inherits scene global perspective scaling
    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = scene_ps
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None
    coord.change_scene(target_scene="room_inherit", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].perspective_scaling == scene_ps

    # 2. Player custom override takes precedence
    mock_scene.player.perspective_scaling = custom_ps
    coord.change_scene(target_scene="room_override", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].perspective_scaling == custom_ps

    # 3. Player explicitly disabled ignores scene global
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = False
    coord.change_scene(target_scene="room_disabled", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].perspective_scaling is None


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-006", hash="76ca5")
def test_scene_coordinator_applies_player_draw_shadow_per_scene(coordinator_deps: dict[str, MagicMock]) -> None:
    """SceneTransitionCoordinator applies scene.player.draw_shadow to the player on every scene load."""
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )

    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None

    mock_scene.player.draw_shadow = True
    coord.change_scene(target_scene="room_shadow_on", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].draw_shadow is True

    mock_scene.player.draw_shadow = False
    coord.change_scene(target_scene="room_shadow_off", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].draw_shadow is False


@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-002", hash="baced")
def test_scene_coordinator_applies_player_anchor_offset_y_and_elevation_per_scene(
    coordinator_deps: dict[str, MagicMock],
) -> None:
    """SceneTransitionCoordinator applies scene.player.anchor_offset_y and elevation on every scene load."""
    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )

    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.player.draw_shadow = False
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None

    mock_scene.player.anchor_offset_y = 12
    mock_scene.player.elevation = 40
    coord.change_scene(target_scene="room_hover", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].anchor_offset_y == 12.0
    assert coordinator_deps["player"].elevation == 40.0

    mock_scene.player.anchor_offset_y = 0
    mock_scene.player.elevation = 0
    coord.change_scene(target_scene="room_ground", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].anchor_offset_y == 0.0
    assert coordinator_deps["player"].elevation == 0.0


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_scene_coordinator_inherits_player_manifest_defaults_and_overrides(
    coordinator_deps: dict[str, MagicMock],
    tmp_path,
) -> None:
    """SceneTransitionCoordinator inherits Player visuals from ManifestSpriteSheet and applies scene overrides."""
    from pacframework.rendering.animation.manifest import ManifestSpriteSheet

    manifest_file = tmp_path / "player.yaml"
    manifest_file.write_text(
        "sprite_id: player\n"
        "image: player.png\n"
        "frame_size:\n  width: 64\n  height: 64\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 10\n  elevation: 24\n",
        encoding="utf-8",
        newline="\n",
    )
    coordinator_deps["player"].animator = ManifestSpriteSheet(manifest_path=manifest_file)

    mock_bus = MagicMock(spec=EventBus)
    coord = SceneTransitionCoordinator(
        scene_manager=coordinator_deps["scene_manager"],
        player=coordinator_deps["player"],
        camera_controller=coordinator_deps["camera_controller"],
        viewport_coordinator=coordinator_deps["viewport_coordinator"],
        cutscene_runner=coordinator_deps["cutscene_runner"],
        config=coordinator_deps["config"],
        event_bus=mock_bus,
    )

    mock_scene = MagicMock()
    mock_scene.player.perspective_scaling = None
    mock_scene.player.is_inheriting_perspective = True
    mock_scene.scenery.perspective_scaling = None
    mock_scene.scenery.world_bounds = None
    mock_scene.initial_cutscene = None
    coordinator_deps["scene_manager"].load_scene.return_value = mock_scene
    coordinator_deps["scene_manager"].current_scene = None

    # Inherited (all None)
    mock_scene.player.draw_shadow = None
    mock_scene.player.anchor_offset_y = None
    mock_scene.player.elevation = None
    coord.change_scene(target_scene="room_inherited", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].draw_shadow is True
    assert coordinator_deps["player"].anchor_offset_y == 10.0
    assert coordinator_deps["player"].elevation == 24.0

    # Explicit scene overrides (including False and 0)
    mock_scene.player.draw_shadow = False
    mock_scene.player.anchor_offset_y = 0
    mock_scene.player.elevation = 0
    coord.change_scene(target_scene="room_override", player_pos=Point(x=100.0, y=150.0))
    assert coordinator_deps["player"].draw_shadow is False
    assert coordinator_deps["player"].anchor_offset_y == 0.0
    assert coordinator_deps["player"].elevation == 0.0
