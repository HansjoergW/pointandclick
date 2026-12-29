"""Unit tests for scene preview isolation and exit suppression."""

from datetime import UTC
from pathlib import Path

import pytest

from pacframework.core.events.scene import SceneChangeRequestedEvent
from pacframework.presentation.preview_bootstrap import create_preview_environment


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-002-C-001", "F-DSN-PREVIEW-RUNNER-004-C-002")
def test_scene_change_suppression_when_isolated(tmp_path: Path) -> None:
    """Test that isolate_scene=True prevents SceneCoordinator from switching rooms."""
    # Setup test game_config.json
    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "game_config.json"
    config_file.write_text(
        """{
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.json",
            "player_sprite": "sprites/player.png"
        },
        "gameplay": {
            "starting_scene": "room_a"
        }
    }""",
        encoding="utf-8",
    )

    # Create dummy scene files and items.json
    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")

    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")

    scenes_dir = data_dir / "scenes"
    for r in ["room_a", "room_b"]:
        scene_content = (
            f'{{"id": "{r}", "player": {{"walkboxes": [{{"id": "main", '
            f'"polygon": [[0,0],[100,0],[100,100],[0,100]]}}]}}, '
            f'"scenery": {{}}, "hotspots": []}}'
        )
        bundle = scenes_dir / r
        bundle.mkdir(parents=True, exist_ok=True)
        (bundle / "scene.json").write_text(scene_content, encoding="utf-8")

    _, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="room_a",
        isolate_scene=True,
    )
    gameplay_view.setup()

    # Verify scene is room_a
    assert gameplay_view.context.scene_manager.current_scene is not None
    assert gameplay_view.context.scene_manager.current_scene.id == "room_a"

    # Trigger change to room_b
    gameplay_view.event_bus.publish(event=SceneChangeRequestedEvent(target_scene="room_b"))

    # Current scene should still be room_a because transition was suppressed
    assert gameplay_view.context.scene_manager.current_scene.id == "room_a"


def test_preview_state_payload_restoration(tmp_path: Path) -> None:
    """Test that state_payload coordinates and inventory are applied upon setup."""
    from datetime import datetime
    from unittest.mock import patch

    from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
    from pacframework.presentation.preview_bootstrap import launch_preview_window

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "game_config.json"
    config_content = (
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png"}, '
        '"gameplay": {"starting_scene": "room_a"}}'
    )
    config_file.write_text(config_content, encoding="utf-8")

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")
    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")

    scenes_dir = data_dir / "scenes" / "room_a"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_json = (
        '{"id": "room_a", "player": {"walkboxes": [{"id": "main", '
        '"polygon": [[0,0],[100,0],[100,100],[0,100]]}]}, "scenery": {}, "hotspots": []}'
    )
    (scenes_dir / "scene.json").write_text(scene_json, encoding="utf-8")

    state_payload = SaveGameDataModel(
        metadata=SaveMetadataModel(
            slot_id="preview",
            scene_id="room_a",
            scene_title="Room A",
            timestamp=datetime.now(UTC),
            thumbnail_file=None,
            playtime_seconds=0.0,
        ),
        scene_id="room_a",
        player_position=(42.0, 84.0),
        player_facing="up",
        inventory=["key_1"],
        ink_state='{"knows_key": true}',
        custom_data={"narrative_variables": {"knows_key": True, "coins": 5}},
    )

    _, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="room_a",
        state_payload=state_payload,
        isolate_scene=False,
    )
    # Mock ink runner story to verify variable injection
    from unittest.mock import MagicMock

    mock_story = MagicMock()
    gameplay_view.ink_runner.story = mock_story

    gameplay_view.setup()

    assert gameplay_view.player.x == 42.0
    assert gameplay_view.player.y == 84.0
    assert str(gameplay_view.player.current_direction) in ("up", "north")
    assert gameplay_view.context.inventory.has_item(item_id="key_1")

    # Verify ink_runner.set_variable was called for the injected narrative variables
    assert mock_story.set_variable.call_count >= 2

    # Also test launch_preview_window (non-visible / headless mock run)
    with patch("arcade.run") as mock_run, patch("arcade.Window.show_view"):
        launch_preview_window(
            project_root=tmp_path,
            scene_id="room_a",
            state_payload=state_payload,
            visible=False,
        )
        mock_run.assert_not_called()

    # Verify background_color is set and view.clear() executes without AttributeError
    assert gameplay_view.background_color is not None
    gameplay_view.clear()


def test_preview_environment_with_explicit_scene_file(tmp_path: Path) -> None:
    """Test that scene_file directly overrides scene loader during preview environment setup."""
    from pacdesigner.state.scene_io import SceneIO

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "game_config.json"
    config_content = (
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png"}, '
        '"gameplay": {"starting_scene": "original_room"}}'
    )
    config_file.write_text(config_content, encoding="utf-8")

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")

    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")

    scenes_dir = data_dir / "scenes" / "original_room"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    orig_json = (
        '{"id": "original_room", "player": {"walkboxes": [{"id": "main", '
        '"polygon": [[0,0],[100,0],[100,100],[0,100]]}]}, '
        '"scenery": {}, "hotspots": []}'
    )
    (scenes_dir / "scene.json").write_text(orig_json, encoding="utf-8")

    staged_scene = SceneIO.create_empty_scene(scene_id="staged_room")
    staged_file = tmp_path / "staged.yaml"
    SceneIO.save_scene(scene=staged_scene, target_path=staged_file)

    _, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="staged_room",
        scene_file=staged_file,
    )
    gameplay_view.setup()

    assert gameplay_view.context.scene_manager.current_scene is not None
    assert gameplay_view.context.scene_manager.current_scene.id == "staged_room"


def test_preview_staged_scene_loads_ink_story_and_configures_camera(tmp_path: Path) -> None:
    """Reproduce TASK-269: staged scene_file preview must still load Ink story and configure camera."""
    from unittest.mock import patch

    from pacdesigner.state.scene_io import SceneIO

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    story_dir = tmp_path / "assets" / "story"
    story_dir.mkdir(parents=True, exist_ok=True)
    story_file = story_dir / "main_story.json"
    story_file.write_text(
        '{"inkVersion": 21, "root": [["done", {"#f": 5, "#n": "g-0"}], null], "listDefs": {}}', encoding="utf-8"
    )

    config_file = config_dir / "game_config.json"
    config_file.write_text(
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png", '
        '"ink_story_file": "story/main_story.json"}, '
        '"gameplay": {"starting_scene": "original_room"}}',
        encoding="utf-8",
    )

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")
    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")
    (data_dir / "scenes").mkdir(parents=True, exist_ok=True)

    staged_scene = SceneIO.create_empty_scene(scene_id="staged_room")
    staged_file = tmp_path / "staged.yaml"
    SceneIO.save_scene(scene=staged_scene, target_path=staged_file)

    _, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="staged_room",
        scene_file=staged_file,
    )

    with patch.object(
        gameplay_view.camera_controller, "set_bounds", wraps=gameplay_view.camera_controller.set_bounds
    ) as mock_set_bounds:
        gameplay_view.setup()

    assert gameplay_view.ink_runner.story is not None
    mock_set_bounds.assert_called_once()


@pytest.mark.spec("F-DSN-PREVIEW-RUNNER-003-C-001", "F-DSN-PREVIEW-RUNNER-003-C-002")
def test_preview_disable_menu_suppresses_menu_ui_and_modals(tmp_path: Path) -> None:
    """Reproduce TASK-269: disable_menu=True must hide HUD menu bar and suppress menu modals."""
    from pacframework.core.events import DialogType, OpenDialogRequestedEvent, TogglePauseRequestedEvent

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "game_config.json"
    config_file.write_text(
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png"}, '
        '"gameplay": {"starting_scene": "room_a"}}',
        encoding="utf-8",
    )

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")
    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")
    scenes_dir = data_dir / "scenes" / "room_a"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    (scenes_dir / "scene.json").write_text(
        '{"id": "room_a", "player": {"walkboxes": [{"id": "main", '
        '"polygon": [[0,0],[100,0],[100,100],[0,100]]}]}, "scenery": {}, "hotspots": []}',
        encoding="utf-8",
    )

    config, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="room_a",
        disable_menu=True,
    )
    gameplay_view.setup()

    from pacframework.presentation.ui.menu_ui import DefaultMenuUI

    assert config.gameplay.allow_menu is False
    assert gameplay_view.ui_manager.get_element_by_type(element_type=DefaultMenuUI) is None
    assert gameplay_view.hud_controller.menu_ui is None

    gameplay_view.event_bus.publish(event=TogglePauseRequestedEvent())
    assert not gameplay_view.ui_manager.has_active_modal()

    gameplay_view.event_bus.publish(event=OpenDialogRequestedEvent(dialog_type=DialogType.SAVE))
    assert not gameplay_view.ui_manager.has_active_modal()


def test_preview_window_initializes_world_camera_for_scrolling(tmp_path: Path) -> None:
    """Preview view created before Window must bind world_camera in setup() so wide scenes scroll."""
    import arcade

    from pacframework.core.navigation.geometry import Point

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "game_config.json").write_text(
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png"}, '
        '"window": {"width": 640, "height": 360}, '
        '"resolution": {"virtual_width": 640, "virtual_height": 360}, '
        '"gameplay": {"starting_scene": "room_wide"}}',
        encoding="utf-8",
    )

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")
    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")
    scenes_dir = data_dir / "scenes" / "room_wide"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    (scenes_dir / "scene.json").write_text(
        '{"id": "room_wide", "player": {"start_point": [100, 40], '
        '"walkboxes": [{"id": "main", "polygon": [[0,0],[1920,0],[1920,100],[0,100]]}]}, '
        '"scenery": {"world_bounds": {"width": 1920, "height": 360}}, "hotspots": []}',
        encoding="utf-8",
    )

    # Mirror fresh-subprocess launch_preview_window order: no Arcade window exists yet
    arcade.close_window()
    _, gameplay_view = create_preview_environment(project_root=tmp_path, scene_id="room_wide")
    assert gameplay_view.viewport_coordinator.world_camera is None

    window = arcade.Window(width=640, height=360, visible=False)
    try:
        window.show_view(new_view=gameplay_view)
        gameplay_view.setup()

        assert gameplay_view.viewport_coordinator.window is window
        assert gameplay_view.viewport_coordinator.world_camera is not None
        assert gameplay_view.viewport_coordinator.gui_camera is not None

        gameplay_view.player.set_position(position=Point(x=1000.0, y=40.0))
        gameplay_view.on_update(1.0)
        assert gameplay_view.viewport_coordinator.world_camera.position.x > 320.0
    finally:
        window.close()


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-005", hash="35e3f")
def test_preview_staged_scene_resolves_scene_local_assets_via_bundle_dir(tmp_path: Path) -> None:
    """Verify staged Scene Debug View resolves scene-local paths against real bundle_dir, not .pac/staging."""
    from pacdesigner.state.scene_io import SceneIO

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "game_config.json").write_text(
        '{"assets": {"assets_dir": "assets"}, "gameplay": {"starting_scene": "saloon_int"}}',
        encoding="utf-8",
    )
    inv_dir = tmp_path / "assets" / "shared" / "inventory"
    inv_dir.mkdir(parents=True)
    (inv_dir / "items.yaml").write_text("items: []\n", encoding="utf-8")
    player_dir = tmp_path / "assets" / "shared" / "sprites" / "player"
    player_dir.mkdir(parents=True)
    (player_dir / "player.yaml").write_text("image: player.png\n", encoding="utf-8")

    bundle_dir = tmp_path / "assets" / "scenes" / "town" / "saloon_int"
    (bundle_dir / "backgrounds").mkdir(parents=True)
    (bundle_dir / "backgrounds" / "bg.png").write_bytes(b"png")
    (bundle_dir / "scene.yaml").write_text(
        "id: saloon_int\ntitle: Saloon\nplayer:\n  walkboxes: []\n"
        "scenery:\n  background_image: backgrounds/bg.png\nhotspots: []\n",
        encoding="utf-8",
    )

    staged_file = tmp_path / ".pac" / "staging" / "staged_scene.yaml"
    staged_file.parent.mkdir(parents=True)
    staged_scene = SceneIO.create_empty_scene(scene_id="saloon_int")
    staged_scene.scenery.background_image = "backgrounds/bg.png"
    SceneIO.save_scene(scene=staged_scene, target_path=staged_file)

    config, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="saloon_int",
        scene_file=staged_file,
        scene_bundle_dir=bundle_dir,
    )
    gameplay_view.setup()

    assert config.gameplay.scene_bundle_dir == bundle_dir
    assert gameplay_view.context.scene_manager.current_scene_bundle_dir == bundle_dir.resolve()
    resolved_bg = config.resolve_scene_asset_path(
        asset_path="backgrounds/bg.png",
        scene_bundle_dir=gameplay_view.context.scene_manager.current_scene_bundle_dir,
    )
    assert resolved_bg == (bundle_dir / "backgrounds" / "bg.png").resolve()


def test_preview_preserves_scene_start_point_when_use_spawn_position_is_false(tmp_path: Path) -> None:
    """Reproduce TASK-333: preview with use_spawn_position=False preserves scene.player.start_point."""
    from datetime import datetime
    from unittest.mock import MagicMock

    from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel

    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    config_content = (
        '{"assets": {"assets_dir": "assets", "scenes_dir": "data/scenes", '
        '"items_file": "data/items.json", "player_sprite": "sprites/player.png"}, '
        '"gameplay": {"starting_scene": "jungle_trail"}}'
    )
    (config_dir / "game_config.json").write_text(config_content, encoding="utf-8")

    data_dir = tmp_path / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "items.json").write_text('{"items": []}', encoding="utf-8")
    sprites_dir = tmp_path / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    (sprites_dir / "player.png").write_bytes(b"")

    scenes_dir = data_dir / "scenes" / "jungle_trail"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_json = (
        '{"id": "jungle_trail", "player": {"start_point": [187, 45], "walkboxes": [{"id": "main", '
        '"polygon": [[15,9],[1209,3],[1200,65],[1070,75],[189,75],[18,55]]}]}, '
        '"scenery": {}, "hotspots": []}'
    )
    (scenes_dir / "scene.json").write_text(scene_json, encoding="utf-8")

    state_payload = SaveGameDataModel(
        metadata=SaveMetadataModel(
            slot_id="preview",
            scene_id="jungle_trail",
            scene_title="Preview: jungle_trail",
            timestamp=datetime.now(UTC),
            thumbnail_file=None,
            playtime_seconds=0.0,
        ),
        scene_id="jungle_trail",
        player_position=(100.0, 100.0),
        player_facing="down",
        inventory=[],
        ink_state="{}",
        custom_data={"preview_mode": True, "use_spawn_position": False},
    )

    _, gameplay_view = create_preview_environment(
        project_root=tmp_path,
        scene_id="jungle_trail",
        state_payload=state_payload,
    )
    gameplay_view.ink_runner.story = MagicMock()
    gameplay_view.setup()

    assert gameplay_view.player.x == 187.0
    assert gameplay_view.player.y == 45.0
