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
    scenes_dir.mkdir(parents=True, exist_ok=True)
    for r in ["room_a", "room_b"]:
        scene_content = (
            f'{{"id": "{r}", "player": {{"walkbox": [[0,0],[100,0],[100,100],[0,100]]}}, '
            f'"scenery": {{}}, "hotspots": []}}'
        )
        (scenes_dir / f"{r}.json").write_text(scene_content, encoding="utf-8")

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

    scenes_dir = data_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    scene_json = (
        '{"id": "room_a", "player": {"walkbox": [[0,0],[100,0],[100,100],[0,100]]}, "scenery": {}, "hotspots": []}'
    )
    (scenes_dir / "room_a.json").write_text(scene_json, encoding="utf-8")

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

    scenes_dir = data_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    orig_json = (
        '{"id": "original_room", "player": {"walkbox": [[0,0],[100,0],[100,100],[0,100]]}, '
        '"scenery": {}, "hotspots": []}'
    )
    (scenes_dir / "original_room.json").write_text(orig_json, encoding="utf-8")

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
