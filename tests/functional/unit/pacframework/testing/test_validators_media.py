"""Unit tests for pacframework.testing.validators_media (DOC-OBJ-001, DOC-SPR-001)."""

from pathlib import Path

import pytest
import yaml
from PIL import Image

from pacframework.testing.validators_media import (
    validate_object_sheet_manifests,
    validate_sprite_manifests,
)


def _create_png(*, path: Path, size: tuple[int, int]) -> None:
    """Write a minimal RGBA PNG image with the given dimensions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", size, (255, 0, 0, 255)).save(path)


def _write_yaml(*, path: Path, payload: dict[str, object]) -> None:
    """Serialize a dictionary payload to YAML."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


@pytest.mark.feature("F-FW-TESTING-002", hash="3918f")
@pytest.mark.constraint("F-FW-TESTING-002-C-006", hash="102c5")
class TestValidateObjectSheetManifests:
    """Tests for validate_object_sheet_manifests (DOC-OBJ-001)."""

    def test_no_assets_dir_is_noop(self, tmp_path: Path) -> None:
        """Missing assets/ directory passes silently."""
        validate_object_sheet_manifests(game_root=tmp_path)

    def test_valid_shared_and_scene_object_sheets_pass(self, tmp_path: Path) -> None:
        """Valid Object-Sheet Manifests under shared/objects and scenes/**/objects pass."""
        shared_dir = tmp_path / "assets" / "shared" / "objects"
        _create_png(path=shared_dir / "props.png", size=(256, 128))
        _write_yaml(
            path=shared_dir / "props.yaml",
            payload={
                "sheet_id": "shared_props",
                "image": "props.png",
                "objects": {
                    "barrel": {"x": 0, "y": 0, "width": 64, "height": 64},
                    "crate": {"x": 64, "y": 64, "width": 192, "height": 64},
                },
            },
        )

        scene_obj_dir = tmp_path / "assets" / "scenes" / "town" / "saloon" / "objects"
        _create_png(path=scene_obj_dir / "saloon_sheet.png", size=(100, 100))
        _write_yaml(
            path=scene_obj_dir / "saloon_sheet.yaml",
            payload={
                "sheet_id": "saloon_props",
                "image": "saloon_sheet.png",
                "objects": {"bottle": {"x": 10, "y": 20, "width": 30, "height": 40}},
            },
        )

        validate_object_sheet_manifests(game_root=tmp_path)

    def test_region_out_of_bounds_fails(self, tmp_path: Path) -> None:
        """Region exceeding backing PNG width or height raises AssertionError."""
        obj_dir = tmp_path / "assets" / "shared" / "objects"
        _create_png(path=obj_dir / "sheet.png", size=(100, 100))
        _write_yaml(
            path=obj_dir / "sheet.yaml",
            payload={
                "sheet_id": "oob_sheet",
                "image": "sheet.png",
                "objects": {"lamp": {"x": 80, "y": 10, "width": 30, "height": 20}},
            },
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-OBJ-001.*lamp.*exceeds backing image bounds"):
            validate_object_sheet_manifests(game_root=tmp_path)

    def test_missing_backing_png_fails(self, tmp_path: Path) -> None:
        """Missing backing PNG raises AssertionError."""
        obj_dir = tmp_path / "assets" / "shared" / "objects"
        _write_yaml(
            path=obj_dir / "sheet.yaml",
            payload={
                "sheet_id": "missing_png",
                "image": "nonexistent.png",
                "objects": {"mug": {"x": 0, "y": 0, "width": 16, "height": 16}},
            },
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-OBJ-001.*not found"):
            validate_object_sheet_manifests(game_root=tmp_path)

    def test_invalid_schema_fails(self, tmp_path: Path) -> None:
        """Invalid ObjectSheetManifestModel schema raises AssertionError."""
        obj_dir = tmp_path / "assets" / "shared" / "objects"
        _write_yaml(
            path=obj_dir / "bad.yaml",
            payload={"sheet_id": "", "image": "bad.png", "objects": {}},
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-OBJ-001.*invalid ObjectSheetManifestModel"):
            validate_object_sheet_manifests(game_root=tmp_path)


@pytest.mark.feature("F-FW-TESTING-002", hash="3918f")
@pytest.mark.constraint("F-FW-TESTING-002-C-007", hash="5fc2d")
class TestValidateSpriteManifests:
    """Tests for validate_sprite_manifests (DOC-SPR-001)."""

    def test_valid_sprite_manifests_and_definition_skip_pass(self, tmp_path: Path) -> None:
        """Valid sprite manifests pass while *_definition.yaml and LPC layer configs are skipped."""
        spr_dir = tmp_path / "assets" / "shared" / "sprites" / "hero"
        _create_png(path=spr_dir / "hero_sheet.png", size=(192, 128))
        _write_yaml(
            path=spr_dir / "hero.yaml",
            payload={
                "sprite_id": "hero",
                "image": "hero_sheet.png",
                "frame_size": {"width": 64, "height": 64},
                "animations": {
                    "idle_south": {"frames": [[0, 0]], "fps": 1.0, "loop": True},
                    "walk_south": {"frames": [0, 1, 2, 3, 4, 5], "fps": 8.0, "loop": True},
                },
            },
        )
        # Non-manifest LPC definition config should be ignored
        _write_yaml(
            path=spr_dir / "hero_definition.yaml",
            payload={"body_type": "male", "layers": {"body": "light"}},
        )
        _write_yaml(
            path=spr_dir / "hero_lpc_layers.yaml",
            payload={"layers": {"body": "light"}},
        )

        validate_sprite_manifests(game_root=tmp_path)

    def test_scene_sprite_manifest_with_oob_coord_fails(self, tmp_path: Path) -> None:
        """Out-of-bounds [col, row] frame coordinate raises AssertionError."""
        spr_dir = tmp_path / "assets" / "scenes" / "town" / "plaza" / "sprites"
        _create_png(path=spr_dir / "bird.png", size=(128, 64))
        _write_yaml(
            path=spr_dir / "bird.yaml",
            payload={
                "sprite_id": "bird",
                "image": "bird.png",
                "frame_size": {"width": 64, "height": 64},
                "animations": {
                    "loop": {"frames": [[0, 0], [2, 0]], "fps": 6.0, "loop": True},
                },
            },
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-SPR-001.*loop.*out of grid bounds"):
            validate_sprite_manifests(game_root=tmp_path)

    def test_linear_frame_index_out_of_bounds_fails(self, tmp_path: Path) -> None:
        """Out-of-bounds linear integer frame index raises AssertionError."""
        spr_dir = tmp_path / "assets" / "shared" / "sprites" / "fx"
        _create_png(path=spr_dir / "spark.png", size=(64, 64))
        _write_yaml(
            path=spr_dir / "spark.yaml",
            payload={
                "sprite_id": "spark",
                "image": "spark.png",
                "frame_size": {"width": 32, "height": 32},
                "animations": {
                    "loop": {"frames": [0, 1, 2, 3, 4], "fps": 10.0, "loop": True},
                },
            },
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-SPR-001.*frame 4.*out of grid bounds"):
            validate_sprite_manifests(game_root=tmp_path)

    def test_missing_backing_png_fails(self, tmp_path: Path) -> None:
        """Missing spritesheet PNG raises AssertionError."""
        spr_dir = tmp_path / "assets" / "shared" / "sprites" / "npc"
        _write_yaml(
            path=spr_dir / "npc.yaml",
            payload={
                "sprite_id": "npc",
                "image": "missing.png",
                "frame_size": {"width": 64, "height": 64},
                "animations": {"idle_south": {"frames": [[0, 0]], "fps": 1.0}},
            },
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-SPR-001.*not found"):
            validate_sprite_manifests(game_root=tmp_path)

    def test_invalid_schema_fails(self, tmp_path: Path) -> None:
        """Invalid SpriteManifestModel raises AssertionError."""
        spr_dir = tmp_path / "assets" / "shared" / "sprites" / "broken"
        _write_yaml(
            path=spr_dir / "broken.yaml",
            payload={"sprite_id": "broken", "image": "broken.png"},
        )

        with pytest.raises(AssertionError, match=r"(?s)DOC-SPR-001.*invalid SpriteManifestModel"):
            validate_sprite_manifests(game_root=tmp_path)
