"""Unit tests for universal data loading and SceneLoader (JSON and YAML)."""

import json
from pathlib import Path

import pytest
import yaml
from tests.support.paths import SUPPORT_SCENES_DIR

from pacframework.core.json.loader import SceneBundleInfo, SceneLoader, load_data_file
from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import InvalidAssetManifestError, SceneNotFoundError

SCENES_PATH = SUPPORT_SCENES_DIR


def test_scene_loader_valid_scene():
    scene = SceneLoader.load_scene(scenes_path=SCENES_PATH, scene_id="scene_primary")
    assert isinstance(scene, SceneModel)
    assert scene.id == "scene_primary"


def test_scene_loader_not_found():
    with pytest.raises(SceneNotFoundError):
        SceneLoader.load_scene(scenes_path=SCENES_PATH, scene_id="non_existent_scene_xyz")


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-003", hash="44755")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-003-C-001", hash="3cc7e")
def test_load_data_file_json_and_yaml(tmp_path: Path) -> None:
    """Verify load_data_file correctly parses .json, .yaml, and .yml files."""
    payload = {"title": "Test Scene", "count": 42, "nested": {"key": "value"}}

    json_file = tmp_path / "test.json"
    json_file.write_text(json.dumps(payload), encoding="utf-8")

    yaml_file = tmp_path / "test.yaml"
    yaml_file.write_text(yaml.safe_dump(payload), encoding="utf-8")

    yml_file = tmp_path / "test.yml"
    yml_file.write_text(yaml.safe_dump(payload), encoding="utf-8")

    assert load_data_file(path=json_file) == payload
    assert load_data_file(path=yaml_file) == payload
    assert load_data_file(path=yml_file) == payload


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-003-C-004", hash="ff93c")
def test_load_data_file_errors(tmp_path: Path) -> None:
    """Verify load_data_file handles missing files, non-dict roots, and fallback parsing."""
    # 1. Missing file
    with pytest.raises(FileNotFoundError, match="Data file not found"):
        load_data_file(path=tmp_path / "missing.yaml")

    # 2. Non-dictionary YAML (e.g. list root)
    list_file = tmp_path / "list.yaml"
    list_file.write_text("- item1\n- item2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must contain a root dictionary"):
        load_data_file(path=list_file)

    # 3. File without standard extension but valid json/yaml content
    custom_ext_file = tmp_path / "config.custom"
    custom_ext_file.write_text(json.dumps({"custom": True}), encoding="utf-8")
    assert load_data_file(path=custom_ext_file) == {"custom": True}


def test_load_data_file_rejects_binary_image_with_domain_error(tmp_path: Path) -> None:
    """Verify load_data_file raises InvalidAssetManifestError instead of UnicodeDecodeError on binary images."""
    png_file = tmp_path / "sprite.png"
    png_file.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
    with pytest.raises(InvalidAssetManifestError, match="Cannot parse binary image"):
        load_data_file(path=png_file)


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-003-C-002", hash="1e91a")
@pytest.mark.feature("F-FW-PROJECT-LAYOUT-003", hash="244a5")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-003-C-001", hash="b5bdd")
@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-003-C-004", hash="4b446")
def test_scene_loader_discovers_yaml_and_json(tmp_path: Path) -> None:
    """Verify SceneLoader discovers Scene Bundles at 0 and 1 Zone depth for .yaml, .yml, and .json."""
    scenes_dir = tmp_path / "scenes"
    scenes_dir.mkdir()

    base_scene = {
        "title": "Alley Scene",
        "player": {
            "start_point": [10, 20],
            "walkboxes": [{"id": "main", "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]}],
        },
        "scenery": {"background_image": "alley.png"},
        "hotspots": [],
    }

    yaml_scene_data = {**base_scene, "id": "alley", "scenery": {"background_image": "alley.png"}}
    json_scene_data = {**base_scene, "id": "street", "scenery": {"background_image": "street.png"}}

    # Depth 0 (ungrouped)
    (scenes_dir / "alley").mkdir()
    (scenes_dir / "alley" / "scene.yaml").write_text(yaml.safe_dump(yaml_scene_data), encoding="utf-8")
    # Nested asset subfolder should be ignored
    (scenes_dir / "alley" / "objects" / "nested").mkdir(parents=True)
    (scenes_dir / "alley" / "objects" / "nested" / "scene.yaml").write_text("id: ignored\n", encoding="utf-8")

    # Depth 1 (zone-grouped)
    (scenes_dir / "noir" / "street").mkdir(parents=True)
    (scenes_dir / "noir" / "street" / "scene.json").write_text(json.dumps(json_scene_data), encoding="utf-8")

    bundles = SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)
    assert bundles == [
        SceneBundleInfo(
            scene_id="alley",
            scene_file=scenes_dir / "alley" / "scene.yaml",
            bundle_dir=scenes_dir / "alley",
            zone=None,
        ),
        SceneBundleInfo(
            scene_id="street",
            scene_file=scenes_dir / "noir" / "street" / "scene.json",
            bundle_dir=scenes_dir / "noir" / "street",
            zone="noir",
        ),
    ]

    alley_model = SceneLoader.load_scene(scenes_path=scenes_dir, scene_id="alley")
    assert alley_model.id == "alley"
    assert alley_model.scenery.background_image == "alley.png"

    street_model = SceneLoader.load_scene(scenes_path=scenes_dir, scene_id="street")
    assert street_model.id == "street"
    assert street_model.scenery.background_image == "street.png"

    with pytest.raises(SceneNotFoundError):
        SceneLoader.load_scene(scenes_path=scenes_dir, scene_id="non_existent")


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-003-C-002", hash="e316c")
def test_scene_loader_rejects_mismatched_bundle_dir_id(tmp_path: Path) -> None:
    """Verify SceneLoader raises ValueError when scene.id != bundle_dir.name."""
    scenes_dir = tmp_path / "scenes"
    bundle = scenes_dir / "town" / "saloon_int"
    bundle.mkdir(parents=True)
    data = {
        "id": "wrong_id",
        "title": "Saloon",
        "player": {
            "start_point": [10, 20],
            "walkboxes": [{"id": "main", "polygon": [[0, 0], [100, 0], [100, 100], [0, 100]]}],
        },
        "scenery": {},
        "hotspots": [],
    }
    (bundle / "scene.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValueError, match="Scene ID mismatch"):
        SceneLoader.load_scene(scenes_path=scenes_dir, scene_id="saloon_int")


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-003-C-003", hash="d446b")
def test_scene_loader_rejects_duplicate_ids_and_multi_format_conflicts(tmp_path: Path) -> None:
    """Verify duplicate scene_ids across Zones and multi-format bundles raise ValueError."""
    scenes_dir = tmp_path / "scenes"
    (scenes_dir / "zone_a" / "shared_room").mkdir(parents=True)
    (scenes_dir / "zone_a" / "shared_room" / "scene.yaml").write_text("id: shared_room\n", encoding="utf-8")
    (scenes_dir / "zone_b" / "shared_room").mkdir(parents=True)
    (scenes_dir / "zone_b" / "shared_room" / "scene.yaml").write_text("id: shared_room\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate scene_id 'shared_room'"):
        SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)

    # Multi-format conflict inside single bundle
    conflict_dir = tmp_path / "conflict_scenes" / "room_x"
    conflict_dir.mkdir(parents=True)
    (conflict_dir / "scene.yaml").write_text("id: room_x\n", encoding="utf-8")
    (conflict_dir / "scene.json").write_text('{"id": "room_x"}', encoding="utf-8")

    with pytest.raises(ValueError, match="multiple scene definition files"):
        SceneLoader.discover_scene_bundles(scenes_path=tmp_path / "conflict_scenes")


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-003-C-001", hash="b5bdd")
def test_scene_loader_rejects_invalid_zone_name(tmp_path: Path) -> None:
    """Verify invalid Zone folder names raise ValueError."""
    scenes_dir = tmp_path / "scenes"
    bad_bundle = scenes_dir / "bad zone!" / "room_a"
    bad_bundle.mkdir(parents=True)
    (bad_bundle / "scene.yaml").write_text("id: room_a\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid Zone directory name"):
        SceneLoader.discover_scene_bundles(scenes_path=scenes_dir)
