from pathlib import Path

import pytest

from pacframework.core.json.loader import SceneLoader
from pacframework.core.scene.models import SceneModel
from pacframework.exceptions import SceneNotFoundError

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"


def test_scene_loader_valid_scene():
    scene = SceneLoader.load_scene(scenes_path=SCENES_PATH, scene_id="scene_primary")
    assert isinstance(scene, SceneModel)
    assert scene.id == "scene_primary"


def test_scene_loader_not_found():
    with pytest.raises(SceneNotFoundError):
        SceneLoader.load_scene(scenes_path=SCENES_PATH, scene_id="non_existent_scene_xyz")
