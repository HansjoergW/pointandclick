"""Unit tests for pacframework.testing pytest plugin."""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pacframework.testing.pytest_plugin import (
    PACComplianceFile,
    PACComplianceItem,
    _find_pac_game_root,
    _resolve_game_config_file,
    pytest_addoption,
    pytest_collect_file,
)


@pytest.mark.feature("F-FW-TESTING-001", hash="c4995")
@pytest.mark.constraint("F-FW-TESTING-001-C-001", hash="d197e")
def test_pytest_addoption() -> None:
    """Test that pytest options are registered cleanly without raising."""
    parser = MagicMock(spec=pytest.Parser)
    group = MagicMock()
    parser.getgroup.return_value = group

    pytest_addoption(parser=parser)
    parser.getgroup.assert_called_once_with("pacframework", "PACFramework testing options")
    assert group.addoption.call_count == 2


def test_find_pac_game_root(tmp_path: Path) -> None:
    """Test game root discovery by upward traversal."""
    game_dir = tmp_path / "my_game"
    config_dir = game_dir / "assets" / "config"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "game_config.yaml"
    config_file.write_text("{}", encoding="utf-8")

    sub_dir = game_dir / "tests" / "compliance"
    sub_dir.mkdir(parents=True)

    discovered = _find_pac_game_root(start_dir=sub_dir)
    assert discovered == game_dir

    # When no config file exists
    assert _find_pac_game_root(start_dir=tmp_path / "other") is None


def test_resolve_game_config_file(tmp_path: Path) -> None:
    """Test resolving config file location in game root."""
    assert _resolve_game_config_file(game_root=tmp_path) is None

    config_in_root = tmp_path / "game_config.json"
    config_in_root.write_text("{}", encoding="utf-8")
    assert _resolve_game_config_file(game_root=tmp_path) == config_in_root

    # When assets/config exists, it takes precedence
    assets_config = tmp_path / "assets" / "config" / "game_config.yaml"
    assets_config.parent.mkdir(parents=True)
    assets_config.write_text("{}", encoding="utf-8")
    assert _resolve_game_config_file(game_root=tmp_path) == assets_config


def test_pytest_collect_file_disabled(tmp_path: Path) -> None:
    """Test that collection returns None when compliance is disabled or path doesn't match."""
    parent = MagicMock(spec=pytest.Collector)
    parent.config.getoption.side_effect = lambda opt, default=None: True if opt == "--disable-pac-compliance" else None

    dummy_file = tmp_path / "test_something.py"
    assert pytest_collect_file(file_path=dummy_file, parent=parent) is None


@pytest.mark.constraint("F-FW-TESTING-001-C-002", hash="05030")
def test_pac_compliance_file_collection(tmp_path: Path) -> None:
    """Test collecting compliance items from a synthetic PAC game configuration."""
    game_root = tmp_path / "test_game"
    assets_dir = game_root / "assets"
    config_dir = assets_dir / "config"
    scenes_dir = assets_dir / "data" / "scenes"
    i18n_dir = assets_dir / "i18n"
    story_dir = assets_dir / "story"

    scenes_dir.mkdir(parents=True)
    config_dir.mkdir(parents=True)
    i18n_dir.mkdir(parents=True)
    story_dir.mkdir(parents=True)

    # Assets & Items
    items_file = assets_dir / "data" / "items.yaml"
    items_file.write_text("items:\n  - id: item.key\n", encoding="utf-8")

    player_sheet = assets_dir / "sprites" / "player.png"
    player_sheet.parent.mkdir(parents=True)
    player_sheet.write_text("fake", encoding="utf-8")

    story_file = story_dir / "main_story.json"
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"global decl": ["ev", False, {"VAR=": "has_item_key"}, "/ev", "end", None]},
        ],
        "listDefs": {},
    }
    story_file.write_text(json.dumps(story_data), encoding="utf-8")

    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "strings.json").write_text(json.dumps({"greeting": "Hi"}), encoding="utf-8")

    config_data = {
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.yaml",
            "player_sprite": "sprites/player.png",
            "ink_story_file": "story/main_story.json",
        },
        "i18n": {
            "i18n_dir": "i18n",
            "default_language": "en",
        },
        "window": {"title": "Test Game"},
    }
    config_file = config_dir / "game_config.json"
    config_file.write_text(json.dumps(config_data), encoding="utf-8")

    # Mock pytest collector parent
    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    collector = PACComplianceFile.from_parent(parent, path=config_file)
    items = collector.collect()

    item_names = [it.name for it in items]
    assert "test_game_config_paths" in item_names
    assert "test_i18n_parity" in item_names
    assert "test_i18n_no_duplicate_keys" in item_names
    assert "test_i18n_values_and_placeholders" in item_names
    assert "test_i18n_key_references" in item_names
    assert "test_item_narrative_compliance" in item_names
    assert "test_ink_knots" in item_names
    assert "test_ink_story_freshness" in item_names
    assert "test_advisory_content_file_sizes" in item_names
    assert "test_advisory_orphan_i18n_keys" in item_names
    assert "test_advisory_i18n_namespace_alignment" in item_names
    assert "test_advisory_identical_translations" in item_names
    assert "test_advisory_unreferenced_ink_knots" in item_names
    assert "test_advisory_parallax_layer_coverage" in item_names
    assert "test_object_sheet_manifests" in item_names
    assert "test_sprite_manifests" in item_names
    assert "test_parallax_layer_coverage" in item_names

    # Verify that runtest succeeds on generated items
    for it in items:
        assert isinstance(it, PACComplianceItem)
        it.runtest()


def test_pac_compliance_item_repr_and_reportinfo(tmp_path: Path) -> None:
    """Test PACComplianceItem repr_failure and reportinfo."""
    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    item = PACComplianceItem.from_parent(
        parent,
        name="test_dummy_rule",
        compliance_id="RULE-TST-001",
        validator_func=lambda: None,
    )

    # reportinfo
    path, line, desc = item.reportinfo()
    assert line == 0
    assert "RULE-TST-001" in desc
    assert "test_dummy_rule" in desc

    # repr_failure
    excinfo = MagicMock()
    excinfo.value = "validation failed with missing asset"
    msg = item.repr_failure(excinfo=excinfo)
    assert "PAC Compliance [RULE-TST-001] failed: validation failed with missing asset" in msg


def test_pac_compliance_file_with_asset_catalog(tmp_path: Path) -> None:
    """Test PACComplianceFile collects and runs test_asset_catalog item when catalog is present."""
    game_root = tmp_path / "test_game"
    assets_dir = game_root / "assets"
    config_dir = assets_dir / "config"
    scenes_dir = assets_dir / "data" / "scenes"
    i18n_dir = assets_dir / "i18n"
    story_dir = assets_dir / "story"

    scenes_dir.mkdir(parents=True)
    config_dir.mkdir(parents=True)
    i18n_dir.mkdir(parents=True)
    story_dir.mkdir(parents=True)

    items_file = assets_dir / "data" / "items.yaml"
    items_file.write_text("items:\n  - id: item.key\n", encoding="utf-8")

    player_sheet = assets_dir / "sprites" / "player.png"
    player_sheet.parent.mkdir(parents=True)
    player_sheet.write_text("fake", encoding="utf-8")

    story_file = story_dir / "main_story.json"
    story_data = {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {"global decl": ["ev", False, {"VAR=": "has_item_key"}, "/ev", "end", None]},
        ],
        "listDefs": {},
    }
    story_file.write_text(json.dumps(story_data), encoding="utf-8")

    en_dir = i18n_dir / "en"
    en_dir.mkdir()
    (en_dir / "strings.json").write_text(json.dumps({"greeting": "Hi"}), encoding="utf-8")

    # Add assets.json for asset catalog validation
    assets_cat = assets_dir / "data" / "assets.json"
    assets_cat.write_text(json.dumps({"assets": []}), encoding="utf-8")

    config_data = {
        "assets": {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.yaml",
            "player_sprite": "sprites/player.png",
            "ink_story_file": "story/main_story.json",
        },
        "i18n": {
            "i18n_dir": "i18n",
            "default_language": "en",
        },
        "window": {"title": "Test Game"},
    }
    config_file = config_dir / "game_config.json"
    config_file.write_text(json.dumps(config_data), encoding="utf-8")

    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    collector = PACComplianceFile.from_parent(parent, path=config_file)
    items = collector.collect()
    item_names = [it.name for it in items]
    assert "test_asset_catalog" in item_names

    catalog_item = next(it for it in items if it.name == "test_asset_catalog")
    # Calling runtest will invoke validate_asset_catalog
    catalog_item.runtest()


def test_pytest_collect_file_with_explicit_root(tmp_path: Path) -> None:
    """Test pytest_collect_file when --pac-game-root is explicitly configured."""
    game_root = tmp_path / "game"
    config_dir = game_root / "assets" / "config"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "game_config.json"
    config_file.write_text("{}", encoding="utf-8")

    parent = MagicMock(spec=pytest.Collector)

    def getoption(name: str, default: object = None) -> object:
        if name == "--pac-game-root":
            return str(game_root)
        if name == "--disable-pac-compliance":
            return False
        return default

    parent.config.getoption.side_effect = getoption

    # Matching file
    res = pytest_collect_file(file_path=config_file, parent=parent)
    assert res is not None
    assert isinstance(res, PACComplianceFile)

    # Non-matching file
    other_file = tmp_path / "other.json"
    other_file.write_text("{}", encoding="utf-8")
    assert pytest_collect_file(file_path=other_file, parent=parent) is None


def test_pytest_collect_file_auto_discovery(tmp_path: Path) -> None:
    """Test auto-discovery of game_config.yaml in standard locations."""
    parent = MagicMock(spec=pytest.Collector)
    parent.config.getoption.side_effect = lambda opt, default=None: False

    cfg_yaml = tmp_path / "config" / "game_config.yaml"
    cfg_yaml.parent.mkdir()
    cfg_yaml.write_text("{}", encoding="utf-8")

    res = pytest_collect_file(file_path=cfg_yaml, parent=parent)
    assert res is not None

    non_cfg = tmp_path / "config" / "other.yaml"
    non_cfg.write_text("{}", encoding="utf-8")
    assert pytest_collect_file(file_path=non_cfg, parent=parent) is None


@pytest.mark.constraint("F-FW-TESTING-001-C-003", hash="894ca")
def test_pytest_collection_modifyitems(tmp_path: Path) -> None:
    """Test pytest_collection_modifyitems hook behavior."""
    from pacframework.testing.pytest_plugin import pytest_collection_modifyitems

    session = MagicMock(spec=pytest.Session)
    config = MagicMock(spec=pytest.Config)

    # 1. Disabled via option
    config.getoption.side_effect = lambda opt, default=None: True if opt == "--disable-pac-compliance" else None
    items: list[pytest.Item] = []
    pytest_collection_modifyitems(session=session, config=config, items=items)
    assert len(items) == 0

    # 2. Already contains PACComplianceItem
    dummy_pac_item = MagicMock(spec=PACComplianceItem)
    dummy_pac_item.__class__ = PACComplianceItem
    items = [dummy_pac_item]
    config.getoption.side_effect = lambda opt, default=None: False
    pytest_collection_modifyitems(session=session, config=config, items=items)
    assert len(items) == 1

    # 3. No game root found
    config.getoption.side_effect = lambda opt, default=None: None
    config.rootpath = str(tmp_path / "empty_root")
    items = []
    pytest_collection_modifyitems(session=session, config=config, items=items)
    assert len(items) == 0

    # 4. Valid game root with config file
    game_dir = tmp_path / "mod_game"
    cfg_dir = game_dir / "assets" / "config"
    cfg_dir.mkdir(parents=True)
    cfg_file = cfg_dir / "game_config.json"
    cfg_file.write_text(json.dumps({"window": {"title": "Mod Game"}}), encoding="utf-8")

    config.getoption.side_effect = lambda opt, default=None: str(game_dir) if opt == "--pac-game-root" else False
    items = []
    pytest_collection_modifyitems(session=session, config=config, items=items)
    assert len(items) > 0


def test_pac_fixtures(tmp_path: Path) -> None:
    """Test pac_game_root and pac_game_config fixtures."""
    from pacframework.testing.pytest_plugin import pac_game_config, pac_game_root

    # Setup game
    game_dir = tmp_path / "fixture_game"
    cfg_dir = game_dir / "assets" / "config"
    cfg_dir.mkdir(parents=True)
    cfg_file = cfg_dir / "game_config.json"
    cfg_file.write_text(
        json.dumps(
            {
                "assets": {"assets_dir": "assets"},
                "window": {"title": "Fixture Game"},
            }
        ),
        encoding="utf-8",
    )

    # Fixture with explicit --pac-game-root (invoke unwrapped fixture function)
    root_fn = getattr(pac_game_root, "__wrapped__", pac_game_root)
    config_fn = getattr(pac_game_config, "__wrapped__", pac_game_config)

    request = MagicMock(spec=pytest.FixtureRequest)
    request.config.getoption.side_effect = lambda opt, default=None: (
        str(game_dir) if opt == "--pac-game-root" else default
    )
    resolved_root = root_fn(request=request)
    assert resolved_root == game_dir

    # Fixture loading config successfully
    cfg = config_fn(pac_game_root=resolved_root)
    assert cfg.window.title == "Fixture Game"

    # Fixture error when game config is missing
    empty_dir = tmp_path / "empty_dir"
    empty_dir.mkdir()
    with pytest.raises(FileNotFoundError, match="No game_config file found in game root"):
        config_fn(pac_game_root=empty_dir)

    # Fixture with discovered root from request.path
    test_file_path = game_dir / "tests" / "test_dummy.py"
    test_file_path.parent.mkdir(parents=True)
    request_discovered = MagicMock(spec=pytest.FixtureRequest)
    request_discovered.config.getoption.side_effect = lambda opt, default=None: default
    request_discovered.path = test_file_path
    assert root_fn(request=request_discovered) == game_dir

    # Fixture fallback to Path.cwd()
    request_none = MagicMock(spec=pytest.FixtureRequest)
    request_none.config.getoption.side_effect = lambda opt, default=None: default
    request_none.path = tmp_path / "non_game_dir" / "test_file.py"
    assert root_fn(request=request_none) == Path.cwd()


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-005-C-003", hash="8c8cb")
def test_validate_scene_bundles_and_distributed_i18n(tmp_path: Path) -> None:
    """Verify validate_scene_bundles and distributed i18n parity/reference checks in pytest plugin."""
    from pacframework.core.engine.game_config import PACGameConfig
    from pacframework.testing.validators_i18n import validate_i18n_key_references, validate_i18n_parity
    from pacframework.testing.validators_scenes import validate_scene_bundles

    assets = tmp_path / "assets"
    (assets / "config").mkdir(parents=True)
    (assets / "shared" / "inventory").mkdir(parents=True)
    (assets / "shared" / "inventory" / "items.yaml").write_text("items: []\n", encoding="utf-8")
    (assets / "shared" / "sprites" / "player").mkdir(parents=True)
    (assets / "shared" / "sprites" / "player" / "player.yaml").write_text("sprite_id: player\n", encoding="utf-8")
    (assets / "shared" / "objects").mkdir(parents=True)
    (assets / "shared" / "objects" / "crate.png").write_bytes(b"png")

    i18n_dir = assets / "shared" / "i18n"
    (i18n_dir / "en").mkdir(parents=True)
    (i18n_dir / "de").mkdir(parents=True)
    (i18n_dir / "i18n_manifest.yaml").write_text(
        "default_language: en\nlanguages:\n"
        "  - {code: en, name: English, english_name: English}\n"
        "  - {code: de, name: Deutsch, english_name: German}\n",
        encoding="utf-8",
    )
    (i18n_dir / "en" / "common.yaml").write_text("ui.ok: OK\n", encoding="utf-8")
    (i18n_dir / "de" / "common.yaml").write_text("ui.ok: OK\n", encoding="utf-8")

    bundle = assets / "scenes" / "town" / "saloon"
    (bundle / "backgrounds").mkdir(parents=True)
    (bundle / "backgrounds" / "bg.png").write_bytes(b"png")
    (bundle / "i18n").mkdir(parents=True)
    (bundle / "i18n" / "en.yaml").write_text("scene.saloon.title: Saloon\n", encoding="utf-8")
    (bundle / "i18n" / "de.yaml").write_text("scene.saloon.title: Saloon DE\n", encoding="utf-8")
    (bundle / "scene.yaml").write_text(
        "id: saloon\ntitle: scene.saloon.title\n"
        "player:\n  start_point: [10, 10]\n"
        "  walkboxes:\n    - id: main\n      polygon: [[0, 0], [100, 0], [100, 100], [0, 100]]\n"
        "scenery:\n  background_image: backgrounds/bg.png\n"
        "  drawings:\n    - id: crate\n      type: static_img_object\n      image: shared/objects/crate.png\n"
        "      drawbox:\n        bottom_left: [0, 0]\n        top_right: [10, 10]\n"
        "hotspots: []\n",
        encoding="utf-8",
    )

    cfg_file = assets / "config" / "game_config.yaml"
    cfg_file.write_text("assets:\n  assets_dir: assets\n", encoding="utf-8")
    cfg = PACGameConfig.from_file(path=cfg_file, base_dir=tmp_path)

    # Valid bundle + distributed i18n passes
    validate_scene_bundles(config=cfg)
    validate_i18n_parity(i18n_dir=i18n_dir, default_language="en", scenes_dir=cfg.scenes_dir)
    validate_i18n_key_references(i18n_dir=i18n_dir, default_language="en", scenes_dir=cfg.scenes_dir)

    # Missing scene asset triggers AssertionError
    (bundle / "backgrounds" / "bg.png").unlink()
    with pytest.raises(AssertionError, match="missing scene asset"):
        validate_scene_bundles(config=cfg)


@pytest.mark.feature("F-FW-TESTING-005", hash="9b880")
@pytest.mark.constraint("F-FW-TESTING-005-C-001", hash="46a66")
def test_preproduction_validators_auto_detected_only_when_doc_dir_exists(tmp_path: Path) -> None:
    """Verify PACComplianceFile registers pre-production items only when <game_root>/doc/ exists."""
    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "game_config.yaml"
    config_file.write_text("assets:\n  assets_dir: assets\n", encoding="utf-8")

    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    # Without doc/ -> zero pre-production compliance items
    collector_no_doc = PACComplianceFile.from_parent(parent, path=config_file)
    names_no_doc = [it.name for it in collector_no_doc.collect()]
    assert "test_preproduction_game_scope_sync" not in names_no_doc
    assert "test_preproduction_puzzle_sync" not in names_no_doc
    assert "test_preproduction_asset_tracker_coverage" not in names_no_doc
    assert "test_preproduction_storyboard_bundle_sync" not in names_no_doc
    assert "test_preproduction_lpc_sprite_credits" not in names_no_doc

    # With doc/ -> all three pre-production compliance items registered and runnable
    (tmp_path / "doc").mkdir()
    collector_with_doc = PACComplianceFile.from_parent(parent, path=config_file)
    items_with_doc = collector_with_doc.collect()
    names_with_doc = [it.name for it in items_with_doc]
    assert "test_preproduction_game_scope_sync" in names_with_doc
    assert "test_preproduction_puzzle_sync" in names_with_doc
    assert "test_preproduction_asset_tracker_coverage" in names_with_doc
    assert "test_preproduction_storyboard_bundle_sync" in names_with_doc
    assert "test_preproduction_lpc_sprite_credits" in names_with_doc

    for it in items_with_doc:
        if it.name.startswith("test_preproduction_"):
            assert isinstance(it, PACComplianceItem)
            it.runtest()


def test_pytest_plugin_validates_item_combination_knots_and_combine_fallback(tmp_path: Path) -> None:
    """Verify PACComplianceFile passes items_file and fallback_combine_item_payload to Ink knot checks."""
    assets = tmp_path / "assets"
    (assets / "config").mkdir(parents=True)
    (assets / "scenes").mkdir(parents=True)
    (assets / "shared" / "inventory").mkdir(parents=True)
    (assets / "shared" / "story").mkdir(parents=True)

    story_json = assets / "shared" / "story" / "main_story.json"
    story_json.write_text(
        json.dumps(
            {
                "inkVersion": 21,
                "root": [
                    [["done", {"#n": "g-0"}], None],
                    "done",
                    {
                        "fallback_use": ["^Cannot use.", "\n", "end", None],
                        "fallback_combine": ["^Cannot combine.", "\n", "end", None],
                        "combine_ok": ["^Combined!", "\n", "end", None],
                    },
                ],
                "listDefs": {},
            }
        ),
        encoding="utf-8",
    )
    items_file = assets / "shared" / "inventory" / "items.json"
    items_file.write_text(
        json.dumps(
            {
                "items": [{"id": "item.a", "name": "A"}, {"id": "item.b", "name": "B"}],
                "combinations": [{"items": ["item.a", "item.b"], "action": "ink:combine_ok"}],
            }
        ),
        encoding="utf-8",
    )
    config_file = assets / "config" / "game_config.yaml"
    config_file.write_text(
        "assets:\n"
        "  assets_dir: assets\n"
        "  items_file: shared/inventory/items.json\n"
        "  ink_story_file: shared/story/main_story.json\n"
        "gameplay:\n"
        "  fallback_use_item_payload: ink:fallback_use\n"
        "  fallback_combine_item_payload: ink:fallback_combine\n",
        encoding="utf-8",
    )

    parent = MagicMock(spec=pytest.Collector)
    parent.session = MagicMock()
    parent.config.getoption.side_effect = lambda opt, default=None: default

    collector = PACComplianceFile.from_parent(parent, path=config_file)
    by_name = {it.name: it for it in collector.collect()}
    assert isinstance(by_name["test_ink_knots"], PACComplianceItem)
    assert isinstance(by_name["test_advisory_unreferenced_ink_knots"], PACComplianceItem)
    by_name["test_ink_knots"].runtest()
    by_name["test_advisory_unreferenced_ink_knots"].runtest()
