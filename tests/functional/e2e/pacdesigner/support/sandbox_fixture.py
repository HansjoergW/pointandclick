"""Synthetic project builder and fixtures for pacdesigner E2E testing."""

from pathlib import Path

import pytest
import yaml


@pytest.fixture
def designer_sandbox(tmp_path: Path) -> Path:
    """Create an isolated sandbox project environment for pacdesigner E2E tests.

    Sets up:
    - game_config.yaml
    - assets/backgrounds/room_test.png (dummy 1x1 image or minimal valid PNG)
    - assets/data/scenes/room_test.yaml with a valid 4-point walkbox and sample hotspot.

    Args:
        tmp_path: Pytest temporary directory fixture.

    Returns:
        Path pointing to the root of the isolated project.
    """
    project_root = tmp_path / "sandbox_game"
    scenes_dir = project_root / "assets" / "data" / "scenes"
    bg_dir = project_root / "assets" / "backgrounds"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    bg_dir.mkdir(parents=True, exist_ok=True)

    # 1. game_config.yaml
    config_data = {
        "title": "Sandbox Test Game",
        "version": "1.0.0",
        "window": {"width": 800, "height": 600, "fullscreen": False},
        "virtual_resolution": {"width": 320, "height": 180},
        "starting_scene": "room_test",
        "default_locale": "en",
    }
    with (project_root / "game_config.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f)

    # 2. Minimal valid 1x1 PNG file
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4"
        b"\x00\x00\x00\rIDATx\x9cc`\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    with (bg_dir / "room_test.png").open("wb") as f:
        f.write(png_bytes)

    # 3. assets/data/scenes/room_test.yaml
    scene_data = {
        "id": "room_test",
        "name": "Test Room",
        "background": "assets/backgrounds/room_test.png",
        "walkbox": [
            [10.0, 10.0],
            [100.0, 10.0],
            [100.0, 100.0],
            [10.0, 100.0],
        ],
        "hotspots": [
            {
                "id": "door_1",
                "name": "Test Door",
                "walk_to": [50.0, 15.0],
                "cursor": "door",
                "target_scene": "room_hallway",
                "polygon": [
                    [40.0, 20.0],
                    [60.0, 20.0],
                    [60.0, 80.0],
                    [40.0, 80.0],
                ],
                "actions": {
                    "look": "A test door.",
                    "use": "It is closed.",
                },
            }
        ],
    }
    with (scenes_dir / "room_test.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(scene_data, f, sort_keys=False)

    return project_root
