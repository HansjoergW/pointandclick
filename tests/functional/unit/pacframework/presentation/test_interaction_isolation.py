"""Unit tests for scene preview isolation and exit suppression."""

from pathlib import Path

from pacframework.core.events.scene import SceneChangeRequestedEvent
from pacframework.presentation.preview_bootstrap import create_preview_environment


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
            "player_spritesheet": "sprites/player.png"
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
