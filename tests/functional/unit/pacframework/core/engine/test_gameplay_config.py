"""Unit tests for GameplayConfig settings, defaults, and overrides."""

from pacframework.core.engine.gameplay_config import GameplayConfig


def test_gameplay_config_defaults() -> None:
    """Verifies default values for gameplay settings."""
    cfg = GameplayConfig()

    assert cfg.starting_scene == "intro_scene"
    assert cfg.player_start_position == (160.0, 90.0)
    assert cfg.initial_items == []
    assert cfg.fallback_use_item_payload == "ink:fallback_use_item"
    assert cfg.save_directory == "saves"
    assert cfg.max_slots == 10


def test_gameplay_config_custom_values() -> None:
    """Verifies custom values initialization."""
    cfg = GameplayConfig(
        starting_scene="scene_forest",
        player_start_position=(300.0, 150.0),
        initial_items=["torch", "key"],
        fallback_use_item_payload="ink:cannot_use",
        save_directory="user_saves",
        max_slots=5,
    )

    assert cfg.starting_scene == "scene_forest"
    assert cfg.player_start_position == (300.0, 150.0)
    assert cfg.initial_items == ["torch", "key"]
    assert cfg.fallback_use_item_payload == "ink:cannot_use"
    assert cfg.save_directory == "user_saves"
    assert cfg.max_slots == 5
