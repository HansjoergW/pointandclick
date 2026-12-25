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
    config_dir = project_root / "assets" / "config"
    scenes_dir = project_root / "assets" / "scenes" / "room_test"
    bg_dir = project_root / "assets" / "backgrounds"
    config_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir.mkdir(parents=True, exist_ok=True)
    bg_dir.mkdir(parents=True, exist_ok=True)

    # 1. assets/config/game_config.yaml
    config_data = {
        "title": "Sandbox Test Game",
        "version": "1.0.0",
        "window": {"width": 800, "height": 600, "fullscreen": False},
        "virtual_resolution": {"width": 320, "height": 180},
        "starting_scene": "room_test",
        "default_locale": "en",
    }
    with (config_dir / "game_config.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f)
    # Also write to root for root-level discovery fallback
    with (project_root / "game_config.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f)

    # 2. Minimal valid 320x180 PNG file
    import base64

    png_base64 = (
        "iVBORw0KGgoAAAANSUhEUgAAAUAAAAC0CAIAAABqhmJGAAAACXBIWXMAAA7EAAAOxAGVKw4bAAACJklEQVR4nO3TMQ0AIADAMEAX"
        "IvCvBg88ZEmrYM/m3mcATet3APDOwBBmYAgzMIQZGMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCE"
        "GRjCDAxhBoYwA0OYgSHMwBBmYAgzMIQZGMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxh"
        "BoYwA0OYgSHMwBBmYAgzMIQZGMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxhBoYwA0OY"
        "gSHMwBBmYAgzMIQZGMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxhBoYwA0OYgSHMwBBm"
        "YAgzMIQZGMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxhBoYwA0OYgSHMwBBmYAgzMIQZ"
        "GMIMDGEGhjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxhBoYwA0OYgSHMwBBmYAgzMIQZGMIMDGEG"
        "hjADQ5iBIczAEGZgCDMwhBkYwgwMYQaGMANDmIEhzMAQZmAIMzCEGRjCDAxhBoYwA0OYgSHMwBBmYAgzMIQZGMIMDGEGhjADQ5iB"
        "IczAEGZgCLvcIwIw2UawiAAAAABJRU5ErkJggg=="
    )
    with (bg_dir / "room_test.png").open("wb") as f:
        f.write(base64.b64decode(png_base64))

    # 3. assets/sprites/manifests/barrel_manifest.yaml conforming to SpriteManifestModel
    manifests_dir = project_root / "assets" / "sprites" / "manifests"
    manifests_dir.mkdir(parents=True, exist_ok=True)
    audio_music_dir = project_root / "assets" / "shared" / "audio" / "music"
    audio_amb_dir = project_root / "assets" / "shared" / "audio" / "ambience"
    audio_music_dir.mkdir(parents=True, exist_ok=True)
    audio_amb_dir.mkdir(parents=True, exist_ok=True)
    # Minimal valid 44-byte PCM WAV header (0 samples)
    wav_bytes = (
        b"RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00"
        b"\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00"
    )
    (audio_music_dir / "bgm_test.wav").write_bytes(wav_bytes)
    (audio_amb_dir / "ambience_test.wav").write_bytes(wav_bytes)
    manifest_data = {
        "sprite_id": "barrel",
        "image": "../../backgrounds/room_test.png",
        "frame_size": {"width": 32, "height": 32},
        "animations": {
            "idle": {
                "frames": [0],
                "fps": 1.0,
            }
        },
    }
    with (manifests_dir / "barrel_manifest.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(manifest_data, f)

    # 4. assets/data/scenes/room_test.yaml conforming to SceneModel
    scene_data = {
        "id": "room_test",
        "name": "Test Room",
        "scenery": {
            "background_image": "assets/backgrounds/room_test.png",
            "foreground_image": "assets/backgrounds/room_test.png",
            "drawings": [
                {
                    "id": "barrel_1",
                    "type": "animated_sprite",
                    "image": "assets/sprites/manifests/barrel_manifest.yaml",
                    "movement": {
                        "type": "patrol",
                        "waypoints": [
                            [20.0, 20.0],
                            [80.0, 20.0],
                        ],
                        "speed": 10.0,
                    },
                    "hotspot": {
                        "name": "Rolling Barrel",
                        "walk_to": [20.0, 20.0],
                        "polygon": [
                            [15.0, 15.0],
                            [25.0, 15.0],
                            [25.0, 25.0],
                            [15.0, 25.0],
                        ],
                        "actions": {
                            "look": "A rolling barrel.",
                        },
                    },
                }
            ],
        },
        "player": {
            "start_point": [50.0, 50.0],
            "walkboxes": [
                {
                    "id": "main",
                    "polygon": [
                        [10.0, 10.0],
                        [100.0, 10.0],
                        [100.0, 100.0],
                        [10.0, 100.0],
                    ],
                }
            ],
            "initial_action": "wait",
        },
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
    with (scenes_dir / "scene.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(scene_data, f, sort_keys=False)

    return project_root
