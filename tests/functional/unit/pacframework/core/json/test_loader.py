from pathlib import Path

import pytest

from pacframework.core.json.loader import SceneLoader
from pacframework.core.json.models import SceneModel
from pacframework.exceptions import SceneNotFoundError

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"


def test_scene_loader_valid_scene():
    scene = SceneLoader.load_scene(SCENES_PATH, "room_street")
    assert isinstance(scene, SceneModel)
    assert scene.id == "room_street"


def test_scene_loader_not_found():
    with pytest.raises(SceneNotFoundError):
        SceneLoader.load_scene(SCENES_PATH, "non_existent_scene_xyz")
