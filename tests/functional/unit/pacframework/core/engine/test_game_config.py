"""Unit tests for top-level PACGameConfig parsing, file loading, and sub-config extraction."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import (
    AudioConfig,
    ControlsConfig,
    GameplayConfig,
    I18nConfig,
    PACGameConfig,
    ResolutionConfig,
    WindowConfig,
)


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-004", hash="1ba84")
def test_pac_game_config_from_dict_structured(tmp_path: Path) -> None:
    """Test structured nested dictionary parsing in PACGameConfig."""
    raw_dict = {
        "assets": {
            "assets_dir": "assets",
        },
        "window": {
            "width": 1920,
            "height": 1080,
            "title": "Custom Adventure",
            "fullscreen": True,
        },
        "resolution": {
            "virtual_width": 640,
            "virtual_height": 360,
            "pixel_perfect_filter": False,
        },
        "i18n": {
            "i18n_dir": "data/i18n",
            "default_language": "de",
        },
        "gameplay": {
            "starting_scene": "intro",
            "player_start_position": [200.0, 100.0],
            "initial_items": ["map", "coin"],
            "fallback_use_item_payload": "ink:fallback",
        },
    }

    config = PACGameConfig.from_dict(data=raw_dict, base_dir=tmp_path)

    assert config.assets_dir == (tmp_path / "assets").resolve()
    assert config.window_width == 1920
    assert config.window_height == 1080
    assert config.screen_title == "Custom Adventure"
    assert config.fullscreen is True
    assert config.virtual_width == 640
    assert config.virtual_height == 360
    assert config.pixel_perfect_filter is False
    assert config.i18n_dir == (tmp_path / "assets" / "data" / "i18n").resolve()
    assert config.default_language == "de"
    assert config.starting_scene == "intro"
    assert config.player_start_position == (200.0, 100.0)
    assert config.initial_items == ["map", "coin"]
    assert config.fallback_use_item_payload == "ink:fallback"


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-001", hash="f4f20")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-001", hash="16f75")
def test_pac_game_config_from_file_json(tmp_path: Path) -> None:
    """Test loading configuration from a JSON file."""
    config_file = tmp_path / "game_config.json"
    json_content = {
        "assets": {
            "assets_dir": "game_assets",
        },
        "window": {
            "width": 800,
            "height": 450,
            "title": "JSON Adventure",
        },
        "gameplay": {
            "starting_scene": "lobby",
        },
    }
    config_file.write_text(json.dumps(json_content), encoding="utf-8")

    config = PACGameConfig.from_file(path=config_file)
    assert config.assets_dir == (tmp_path / "game_assets").resolve()
    assert config.window_width == 800
    assert config.window_height == 450
    assert config.screen_title == "JSON Adventure"
    assert config.starting_scene == "lobby"


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-003", hash="48750")
def test_pac_game_config_from_file_missing_file() -> None:
    """Test FileNotFoundError when config file does not exist."""
    with pytest.raises(FileNotFoundError):
        PACGameConfig.from_file(path="non_existent_config.json")


def test_pac_game_config_rejects_flat_dict(tmp_path: Path) -> None:
    """Test that unstructured flat dictionary is rejected and raises ValidationError."""
    raw_flat = {
        "assets_dir": "assets",
        "scenes_dir": "assets/data/scenes",
        "items_file": "assets/data/items.json",
        "player_spritesheet": "assets/sprites/player.png",
        "virtual_width": 1280,
        "virtual_height": 720,
        "screen_title": "Flat Title",
        "starting_scene": "room_street",
    }

    with pytest.raises(ValidationError):
        PACGameConfig.from_dict(data=raw_flat, base_dir=tmp_path)


def test_pac_game_config_missing_assets_dir() -> None:
    """Test validation error when assets_dir is omitted."""
    with pytest.raises(ValidationError):
        PACGameConfig.model_validate({"assets": {}})


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-002", hash="3cb44")
def test_pac_game_config_get_sub_configs(tmp_path: Path) -> None:
    """Test get_window_config and get_resolution_config extractors."""
    config = PACGameConfig(
        assets=AssetConfig(assets_dir=tmp_path / "assets"),
        window=WindowConfig(width=640, height=360, title="SubConfig Test", fullscreen=True),
        resolution=ResolutionConfig(virtual_width=640, virtual_height=360, pixel_perfect_filter=False),
        i18n=I18nConfig(default_language="en"),
        gameplay=GameplayConfig(starting_scene="room_street"),
    )

    win_cfg = config.get_window_config()
    assert win_cfg.width == 640
    assert win_cfg.height == 360
    assert win_cfg.title == "SubConfig Test"
    assert win_cfg.fullscreen is True

    res_cfg = config.get_resolution_config()
    assert res_cfg.virtual_width == 640
    assert res_cfg.virtual_height == 360
    assert res_cfg.pixel_perfect_filter is False


def test_pac_game_config_resolve_asset_path(tmp_path: Path) -> None:
    """Test asset path resolution for absolute, relative, and root-prefixed paths."""
    assets_dir = tmp_path / "game_assets"
    assets_dir.mkdir()
    sample_file = assets_dir / "sounds" / "click.wav"
    sample_file.parent.mkdir()
    sample_file.touch()

    config = PACGameConfig(
        assets=AssetConfig(assets_dir=assets_dir),
        gameplay=GameplayConfig(starting_scene="intro"),
    )

    # 1. Absolute path
    abs_path = Path("C:/arbitrary/absolute/path.ogg") if Path("C:/").exists() else Path("/tmp/path.ogg")
    assert config.resolve_asset_path(path_str=str(abs_path)) == abs_path

    # 2. Relative path
    rel_path = config.resolve_asset_path(path_str="sounds/click.wav")
    assert rel_path == sample_file

    # 3. Path prefixed with root directory name
    prefixed_path = config.resolve_asset_path(path_str="game_assets/sounds/click.wav")
    assert prefixed_path == sample_file


# ---------------------------------------------------------------------------
# Consolidated Sub-Configuration Unit Tests
# ---------------------------------------------------------------------------


def test_resolution_config_defaults_and_custom() -> None:
    """Verifies default and custom virtual resolution and filtering."""
    cfg_default = ResolutionConfig()
    assert cfg_default.virtual_width == 1280
    assert cfg_default.virtual_height == 720
    assert cfg_default.pixel_perfect_filter is True

    cfg_custom = ResolutionConfig(virtual_width=640, virtual_height=360, pixel_perfect_filter=False)
    assert cfg_custom.virtual_width == 640
    assert cfg_custom.virtual_height == 360
    assert cfg_custom.pixel_perfect_filter is False

    with pytest.raises(ValidationError):
        ResolutionConfig(virtual_width=0)
    with pytest.raises(ValidationError):
        ResolutionConfig(virtual_height=-10)


def test_window_config_defaults_and_custom() -> None:
    """Verifies default and custom window parameters and validation."""
    cfg_default = WindowConfig()
    assert cfg_default.width == 1280
    assert cfg_default.height == 720
    assert cfg_default.title == "Point & Click Adventure"
    assert cfg_default.fullscreen is False

    cfg_custom = WindowConfig(width=1920, height=1080, title="Custom Title", fullscreen=True)
    assert cfg_custom.width == 1920
    assert cfg_custom.height == 1080
    assert cfg_custom.title == "Custom Title"
    assert cfg_custom.fullscreen is True

    with pytest.raises(ValidationError):
        WindowConfig(width=0)
    with pytest.raises(ValidationError):
        WindowConfig(height=-50)


def test_controls_config_defaults_and_custom() -> None:
    """Verifies default and custom keybindings mappings."""
    cfg = ControlsConfig()
    assert cfg.keybindings["quick_save"] == "F5"
    assert cfg.keybindings["quick_load"] == "F9"
    assert cfg.keybindings["toggle_debug"] == "F3"
    assert cfg.keybindings["toggle_fullscreen"] == "F11"
    assert cfg.keybindings["toggle_pause"] == "P"

    custom_cfg = ControlsConfig(keybindings={"custom_action": "SPACE", "quick_save": "CTRL+S"})
    assert custom_cfg.keybindings["custom_action"] == "SPACE"
    assert custom_cfg.keybindings["quick_save"] == "CTRL+S"


def test_gameplay_config_defaults_and_custom() -> None:
    """Verifies default and custom gameplay configuration parameters."""
    cfg = GameplayConfig()
    assert cfg.starting_scene == "intro_scene"
    assert cfg.player_start_position == (160.0, 90.0)
    assert cfg.initial_items == []
    assert cfg.fallback_use_item_payload == "ink:fallback_use_item"
    assert cfg.fallback_combine_item_payload is None
    assert cfg.save_directory == "saves"
    assert cfg.max_slots == 10
    assert cfg.allow_scene_transitions is True

    custom = GameplayConfig(
        starting_scene="scene_forest",
        player_start_position=(300.0, 150.0),
        initial_items=["torch", "key"],
        fallback_use_item_payload="ink:cannot_use",
        fallback_combine_item_payload="ink:cannot_combine",
        save_directory="user_saves",
        max_slots=5,
        allow_scene_transitions=False,
    )
    assert custom.starting_scene == "scene_forest"
    assert custom.player_start_position == (300.0, 150.0)
    assert custom.initial_items == ["torch", "key"]
    assert custom.fallback_use_item_payload == "ink:cannot_use"
    assert custom.fallback_combine_item_payload == "ink:cannot_combine"
    assert custom.save_directory == "user_saves"
    assert custom.max_slots == 5
    assert custom.allow_scene_transitions is False

    top_cfg = PACGameConfig.model_validate(
        {
            "assets": {"assets_dir": "assets"},
            "gameplay": {"fallback_combine_item_payload": "ink:combine_nope"},
        }
    )
    assert top_cfg.fallback_combine_item_payload == "ink:combine_nope"
    default_top = PACGameConfig.model_validate({"assets": {"assets_dir": "assets"}})
    assert default_top.fallback_combine_item_payload is None


def test_i18n_config_defaults_and_path_resolution(tmp_path: Path) -> None:
    """Verifies default language codes and path resolution for i18n_dir."""
    cfg = I18nConfig()
    assert cfg.default_language == "en"
    assert cfg.fallback_language == "en"
    assert cfg.i18n_dir is None

    custom = I18nConfig(i18n_dir=tmp_path / "locale", default_language="de", fallback_language="en")
    assert custom.default_language == "de"
    assert custom.fallback_language == "en"
    assert custom.i18n_dir == (tmp_path / "locale").resolve()


@pytest.mark.constraint("F-FW-AUDIO-001-C-003", hash="aa865")
def test_audio_config_defaults_bounds_and_validation() -> None:
    """Verifies audio bus volume levels, bounds checking, and validation."""
    cfg = AudioConfig()
    assert cfg.master_volume == 1.0
    assert cfg.music_volume == 0.8
    assert cfg.ambience_volume == 0.7
    assert cfg.sfx_volume == 1.0
    assert cfg.ui_volume == 1.0
    assert cfg.voice_volume == 1.0
    assert cfg.mute is False
    assert cfg.preload_sounds == []

    custom = AudioConfig(
        master_volume=0.0,
        music_volume=1.0,
        ambience_volume=0.5,
        sfx_volume=0.2,
        ui_volume=0.3,
        voice_volume=0.9,
        mute=True,
    )
    assert custom.master_volume == 0.0
    assert custom.music_volume == 1.0
    assert custom.mute is True

    with pytest.raises(ValidationError):
        AudioConfig(master_volume=-0.1)
    with pytest.raises(ValidationError):
        AudioConfig(music_volume=1.1)


@pytest.mark.feature("F-FW-PROJECT-LAYOUT-004", hash="aff8c")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-001", hash="83af6")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-002", hash="6b9c2")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-003", hash="fbcd3")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-004", hash="2826d")
def test_resolve_scene_asset_path_local_first_shared_and_traversal_guard(tmp_path: Path) -> None:
    """Verify Scene-Local-First resolution, shared/ direct lookup, Zone move invariance, and '..' guard."""
    assets = tmp_path / "assets"
    bundle = assets / "scenes" / "town" / "saloon_int"
    (bundle / "backgrounds").mkdir(parents=True)
    local_bg = bundle / "backgrounds" / "bg.png"
    local_bg.write_bytes(b"png")

    shared_obj = assets / "shared" / "objects" / "barrel.yaml"
    shared_obj.parent.mkdir(parents=True)
    shared_obj.write_text("sheet_id: barrel\n", encoding="utf-8")

    # Also place a same-named file under shared/backgrounds to prove local wins over shared fallback
    (assets / "backgrounds").mkdir(parents=True)
    (assets / "backgrounds" / "bg.png").write_bytes(b"global")

    # Default i18n manifest under shared/i18n auto-discovered
    i18n_dir = assets / "shared" / "i18n"
    i18n_dir.mkdir(parents=True)
    (i18n_dir / "i18n_manifest.yaml").write_text("default_language: en\n", encoding="utf-8")

    cfg = PACGameConfig(assets=AssetConfig(assets_dir=assets))
    assert cfg.shared_dir == (assets / "shared").resolve()
    assert cfg.i18n_dir == i18n_dir.resolve()

    # Local wins
    assert cfg.resolve_scene_asset_path(asset_path="backgrounds/bg.png", scene_bundle_dir=bundle) == local_bg.resolve()
    # Shared prefix resolves directly to assets/shared/...
    assert (
        cfg.resolve_scene_asset_path(asset_path="shared/objects/barrel.yaml", scene_bundle_dir=bundle)
        == shared_obj.resolve()
    )
    # Traversal escaping assets_dir raises ValueError
    with pytest.raises(ValueError, match="escapes assets_dir"):
        cfg.resolve_scene_asset_path(asset_path="../../../../etc/passwd", scene_bundle_dir=bundle)

    # Moving bundle to a different Zone preserves resolution without editing paths
    moved_bundle = assets / "scenes" / "frontier" / "saloon_int"
    moved_bundle.parent.mkdir(parents=True)
    bundle.rename(moved_bundle)
    assert (
        cfg.resolve_scene_asset_path(asset_path="backgrounds/bg.png", scene_bundle_dir=moved_bundle)
        == (moved_bundle / "backgrounds" / "bg.png").resolve()
    )
    assert (
        cfg.resolve_scene_asset_path(asset_path="shared/objects/barrel.yaml", scene_bundle_dir=moved_bundle)
        == shared_obj.resolve()
    )


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-001", hash="f4f20")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-005", hash="1eca3")
def test_main_menu_config_defaults_and_overrides(tmp_path: Path) -> None:
    """Verify MainMenuConfig defaults and declarative YAML overrides on PACGameConfig."""
    assets = tmp_path / "assets"
    assets.mkdir()

    default_cfg = PACGameConfig(assets=AssetConfig(assets_dir=assets))
    assert default_cfg.main_menu.enabled is True
    assert default_cfg.main_menu.title is None
    assert default_cfg.main_menu.background_image is None

    config_file = tmp_path / "game_config.yaml"
    config_file.write_text(
        "assets:\n"
        "  assets_dir: assets\n"
        "main_menu:\n"
        "  enabled: false\n"
        "  title: Custom Adventure\n"
        "  background_image: shared/ui/title_bg.png\n",
        encoding="utf-8",
    )
    loaded = PACGameConfig.from_file(path=config_file, base_dir=tmp_path)
    assert loaded.main_menu.enabled is False
    assert loaded.main_menu.title == "Custom Adventure"
    assert loaded.main_menu.background_image == "shared/ui/title_bg.png"
    assert (
        loaded.resolve_asset_path(path_str=loaded.main_menu.background_image)
        == (assets / "shared" / "ui" / "title_bg.png").resolve()
    )


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-001", hash="f4f20")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-001-C-006", hash="00234")
def test_gameplay_interaction_mode_and_cursor_config(tmp_path: Path) -> None:
    """Verify GameplayConfig interaction_mode/walk_to_on_look/fallback_look_payload and PACGameConfig.cursor."""
    assets = tmp_path / "assets"
    assets.mkdir()

    default_cfg = PACGameConfig(assets=AssetConfig(assets_dir=assets))
    assert default_cfg.gameplay.interaction_mode == "two_button"
    assert default_cfg.gameplay.walk_to_on_look is False
    assert default_cfg.gameplay.fallback_look_payload is None
    assert default_cfg.fallback_look_payload is None
    assert default_cfg.cursor.enabled is True
    assert default_cfg.cursor.show_hover_tooltip is True
    assert default_cfg.cursor.show_verb_hints is True
    assert default_cfg.cursor.assets == {}

    config_file = tmp_path / "game_config.yaml"
    config_file.write_text(
        "assets:\n"
        "  assets_dir: assets\n"
        "gameplay:\n"
        "  interaction_mode: single_click\n"
        "  walk_to_on_look: true\n"
        "  fallback_look_payload: ink:nothing_special\n"
        "cursor:\n"
        "  enabled: false\n"
        "  show_hover_tooltip: false\n"
        "  show_verb_hints: false\n"
        "  assets:\n"
        "    look:\n"
        "      image: shared/ui/cursor_eye.png\n"
        "      pivot_offset: [10, 12]\n",
        encoding="utf-8",
    )
    loaded = PACGameConfig.from_file(path=config_file, base_dir=tmp_path)
    assert loaded.gameplay.interaction_mode == "single_click"
    assert loaded.gameplay.walk_to_on_look is True
    assert loaded.gameplay.fallback_look_payload == "ink:nothing_special"
    assert loaded.fallback_look_payload == "ink:nothing_special"
    assert loaded.cursor.enabled is False
    assert loaded.cursor.show_hover_tooltip is False
    assert loaded.cursor.show_verb_hints is False
    assert loaded.cursor.assets["look"].image == "shared/ui/cursor_eye.png"
    assert loaded.cursor.assets["look"].pivot_offset == (10, 12)
