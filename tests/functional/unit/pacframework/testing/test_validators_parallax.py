"""Unit tests for parallax scenery layer coverage validator and advisory check."""

from pathlib import Path
from typing import Any

import pytest
import yaml
from PIL import Image

from pacframework.core.engine.asset_config import AssetConfig
from pacframework.core.engine.game_config import PACGameConfig, ResolutionConfig
from pacframework.testing.validators_advisories import PACContentAdvisoryWarning
from pacframework.testing.validators_parallax import (
    check_parallax_layer_coverage_advisories,
    validate_parallax_layer_coverage,
)


def _create_project(
    *,
    tmp_path: Path,
    virtual_width: int = 640,
    virtual_height: int = 360,
) -> PACGameConfig:
    """Create a minimal PACGameConfig pointing to tmp_path/assets."""
    assets_dir = tmp_path / "assets"
    (assets_dir / "scenes").mkdir(parents=True, exist_ok=True)
    (assets_dir / "shared").mkdir(parents=True, exist_ok=True)
    return PACGameConfig(
        assets=AssetConfig(assets_dir=assets_dir),
        resolution=ResolutionConfig(virtual_width=virtual_width, virtual_height=virtual_height),
    )


def _write_png(*, path: Path, width: int, height: int) -> None:
    """Create a solid RGBA PNG file of the requested pixel dimensions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (width, height), (120, 80, 40, 255)).save(path)


def _write_scene_bundle(
    *,
    config: PACGameConfig,
    scene_id: str,
    layers: list[dict[str, Any]],
    world_bounds: dict[str, int] | None = None,
) -> Path:
    """Write a minimal Scene Bundle with the given parallax layers and world_bounds."""
    bundle_dir = config.scenes_dir / scene_id
    bundle_dir.mkdir(parents=True, exist_ok=True)
    scenery: dict[str, Any] = {"layers": layers}
    if world_bounds is not None:
        scenery["world_bounds"] = world_bounds
    scene_data: dict[str, Any] = {
        "id": scene_id,
        "player": {
            "start_point": [100, 100],
            "walkboxes": [{"id": "main", "polygon": [[0, 0], [300, 0], [300, 100], [0, 100]]}],
        },
        "scenery": scenery,
        "hotspots": [],
    }
    scene_file = bundle_dir / "scene.yaml"
    scene_file.write_text(yaml.safe_dump(scene_data, sort_keys=False), encoding="utf-8", newline="\n")
    return bundle_dir


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_layer_coverage_passes_for_sufficient_widths(tmp_path: Path) -> None:
    """Full-span background layers meeting viewport + scroll_factor * travel pass validation."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="street",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            {"id": "sky", "image": "backgrounds/sky.png", "z_index": -30, "scroll_factor_x": 0.0},
            {"id": "far", "image": "backgrounds/far.png", "z_index": -20, "scroll_factor_x": 0.25},
            {"id": "mid", "image": "backgrounds/mid.png", "z_index": -10, "scroll_factor_x": 0.5},
            {"id": "main", "image": "backgrounds/main.png", "z_index": -1, "scroll_factor_x": 1.0},
        ],
    )
    # Required widths for V=640, W=1920 (travel=1280): 640, 960, 1280, 1920
    _write_png(path=bundle_dir / "backgrounds" / "sky.png", width=640, height=360)
    _write_png(path=bundle_dir / "backgrounds" / "far.png", width=960, height=360)
    _write_png(path=bundle_dir / "backgrounds" / "mid.png", width=1280, height=360)
    _write_png(path=bundle_dir / "backgrounds" / "main.png", width=1920, height=360)

    validate_parallax_layer_coverage(config=config)


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_layer_coverage_fails_for_narrow_background_layer(tmp_path: Path) -> None:
    """Under-sized non-repeating background layer raises AssertionError with required width."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="canyon",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            {"id": "mid_dunes", "image": "backgrounds/mid.png", "z_index": -10, "scroll_factor_x": 0.5},
        ],
    )
    # Needs 640 + 0.5 * 1280 = 1280px, but image is only 1000px wide
    _write_png(path=bundle_dir / "backgrounds" / "mid.png", width=1000, height=360)

    with pytest.raises(AssertionError, match=r"(?s)DOC-PRX-001.*mid_dunes.*1000\.0px.*1280\.0px"):
        validate_parallax_layer_coverage(config=config)


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_layer_coverage_respects_repeat_and_scale_x(tmp_path: Path) -> None:
    """repeat_x=True skips X check, and scale_x multiplies effective drawn width."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="desert",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            {
                "id": "tiled_clouds",
                "image": "backgrounds/clouds.png",
                "z_index": -30,
                "scroll_factor_x": 0.25,
                "repeat_x": True,
            },
            {
                "id": "scaled_hills",
                "image": "backgrounds/hills.png",
                "z_index": -20,
                "scroll_factor_x": 0.5,
                "scale_x": 2.0,
            },
        ],
    )
    _write_png(path=bundle_dir / "backgrounds" / "clouds.png", width=128, height=360)
    # 640 * scale_x(2.0) = 1280px == required 1280px
    _write_png(path=bundle_dir / "backgrounds" / "hills.png", width=640, height=360)

    validate_parallax_layer_coverage(config=config)


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_layer_coverage_checks_vertical_scroll(tmp_path: Path) -> None:
    """Vertical scrolling scenes validate non-repeating background height against travel_y."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="tower",
        world_bounds={"width": 640, "height": 720},
        layers=[
            {
                "id": "wall_bg",
                "image": "backgrounds/wall.png",
                "z_index": -10,
                "scroll_factor_x": 1.0,
                "scroll_factor_y": 1.25,
            },
        ],
    )
    # scaled_h = world_h * 1.0 = 720px, but scroll_factor_y=1.25 requires 360 + 1.25 * 360 = 810px
    _write_png(path=bundle_dir / "backgrounds" / "wall.png", width=640, height=720)

    with pytest.raises(AssertionError, match=r"wall_bg.*scroll_factor_y=1\.25.*810\.0px"):
        validate_parallax_layer_coverage(config=config)


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_layer_coverage_raises_when_scenes_dir_missing(tmp_path: Path) -> None:
    """Missing scenes directory raises FileNotFoundError."""
    config = PACGameConfig(
        assets=AssetConfig(assets_dir=tmp_path / "missing_assets"),
    )
    with pytest.raises(FileNotFoundError):
        validate_parallax_layer_coverage(config=config)


@pytest.mark.constraint("F-FW-TESTING-004-C-004", hash="c8c3c")
def test_foreground_offset_and_conditional_layers_emit_advisory_not_hard_error(tmp_path: Path) -> None:
    """Foreground (z_index >= 0), offset, and visible_if layers pass hard check and emit ADV-PRX-001."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="saloon_ext",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            # Foreground framing post (z_index > 0, scroll_factor_x=1.25 -> needs 2240px)
            {"id": "fg_post", "image": "backgrounds/fg_post.png", "z_index": 10, "scroll_factor_x": 1.25},
            # Offset background accent (offset_x != 0)
            {
                "id": "offset_banner",
                "image": "backgrounds/banner.png",
                "z_index": -5,
                "scroll_factor_x": 1.0,
                "offset_x": 400,
            },
            # Conditional background overlay (visible_if set)
            {
                "id": "night_glow",
                "image": "backgrounds/glow.png",
                "z_index": -2,
                "scroll_factor_x": 1.0,
                "visible_if": "is_night",
            },
        ],
    )
    _write_png(path=bundle_dir / "backgrounds" / "fg_post.png", width=300, height=360)
    _write_png(path=bundle_dir / "backgrounds" / "banner.png", width=200, height=360)
    _write_png(path=bundle_dir / "backgrounds" / "glow.png", width=500, height=360)

    # Hard validator must NOT fail on foreground, offset, or conditional layers
    validate_parallax_layer_coverage(config=config)

    # Advisory check emits PACContentAdvisoryWarning with all 3 findings
    with pytest.warns(PACContentAdvisoryWarning, match="ADV-PRX-001"):
        findings = check_parallax_layer_coverage_advisories(config=config)

    assert len(findings) == 3
    assert any("fg_post" in f for f in findings)
    assert any("offset_banner" in f for f in findings)
    assert any("night_glow" in f for f in findings)


@pytest.mark.constraint("F-FW-TESTING-004-C-004", hash="c8c3c")
def test_advisory_returns_empty_when_all_layers_cover_or_missing_dir(tmp_path: Path) -> None:
    """No warning emitted when foreground layers cover full span or scenes_dir is missing."""
    missing_config = PACGameConfig(assets=AssetConfig(assets_dir=tmp_path / "absent"))
    assert check_parallax_layer_coverage_advisories(config=missing_config) == []

    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="wide_fg",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            {"id": "fg_full", "image": "backgrounds/fg_full.png", "z_index": 10, "scroll_factor_x": 1.25},
        ],
    )
    # 640 + 1.25 * 1280 = 2240px
    _write_png(path=bundle_dir / "backgrounds" / "fg_full.png", width=2240, height=360)

    assert check_parallax_layer_coverage_advisories(config=config) == []


@pytest.mark.constraint("F-FW-TESTING-002-C-008", hash="64852")
def test_validate_parallax_handles_missing_unreadable_and_empty_layers(tmp_path: Path) -> None:
    """Empty layers, missing image files, and repeat_x+repeat_y are skipped; corrupt bg PNG fails."""
    config = _create_project(tmp_path=tmp_path, virtual_width=640, virtual_height=360)
    _write_scene_bundle(config=config, scene_id="empty_scene", layers=[])
    bundle_dir = _write_scene_bundle(
        config=config,
        scene_id="edge_scene",
        world_bounds={"width": 1920, "height": 360},
        layers=[
            {
                "id": "both_tiled",
                "image": "backgrounds/tiled.png",
                "z_index": -20,
                "repeat_x": True,
                "repeat_y": True,
            },
            {"id": "missing_file", "image": "backgrounds/missing.png", "z_index": -10, "scroll_factor_x": 0.5},
            {"id": "bad_path", "image": "../../escape.png", "z_index": -5, "scroll_factor_x": 0.5},
        ],
    )
    # Missing and escaping paths are delegated to validate_scene_bundles, so coverage validator passes
    validate_parallax_layer_coverage(config=config)

    # Corrupt PNG on a full-span background layer raises hard AssertionError
    corrupt_path = bundle_dir / "backgrounds" / "corrupt.png"
    corrupt_path.parent.mkdir(parents=True, exist_ok=True)
    corrupt_path.write_bytes(b"not-a-valid-png")
    _write_scene_bundle(
        config=config,
        scene_id="edge_scene",
        world_bounds={"width": 1920, "height": 360},
        layers=[{"id": "corrupt_bg", "image": "backgrounds/corrupt.png", "z_index": -10, "scroll_factor_x": 0.5}],
    )
    with pytest.raises(AssertionError, match=r"corrupt_bg.*unreadable"):
        validate_parallax_layer_coverage(config=config)
