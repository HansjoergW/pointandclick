"""Parallax scenery layer coverage validator and advisory check for PAC game projects."""

import warnings
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.json.loader import SceneLoader
from pacframework.core.scene.models import SceneModel, SceneryLayerModel
from pacframework.rendering.layout import calculate_parallax_layer_size
from pacframework.testing.validators_advisories import PACContentAdvisoryWarning

_COVERAGE_EPSILON: float = 1e-3


@dataclass(frozen=True)
class _AxisCoverageCheck:
    """Parameters describing a single axis coverage check for a parallax layer."""

    axis: str
    scaled_extent: float
    offset: int
    scroll_factor: float
    viewport_extent: float
    world_extent: float
    travel: float


def _evaluate_axis_coverage(
    *,
    scene_id: str,
    layer: SceneryLayerModel,
    check: _AxisCoverageCheck,
    hard_errors: list[str],
    advisories: list[str],
) -> None:
    """Evaluate a single axis (X or Y) for parallax coverage and classify finding."""
    max_offset = min(0.0, check.travel * check.scroll_factor)
    required_far = check.viewport_extent + max(0.0, check.travel * check.scroll_factor)
    actual_far = check.scaled_extent + float(check.offset)

    left_gap = float(check.offset) > max_offset + _COVERAGE_EPSILON
    right_gap = actual_far < required_far - _COVERAGE_EPSILON
    if not (left_gap or right_gap):
        return

    is_hard_background = layer.z_index < 0 and layer.visible_if is None and check.offset == 0
    extent_label = "width" if check.axis == "x" else "height"
    msg = (
        f"{scene_id}: layer '{layer.id}' (z_index={layer.z_index}, scroll_factor_{check.axis}={check.scroll_factor}, "
        f"offset_{check.axis}={check.offset}) has effective {extent_label} {check.scaled_extent:.1f}px "
        f"(covers [{check.offset}..{actual_far:.1f}]), but requires [{max_offset:.1f}..{required_far:.1f}] "
        f"(>= {required_far:.1f}px at offset 0 for viewport={check.viewport_extent:.0f}px, "
        f"world={check.world_extent:.0f}px)"
    )
    if is_hard_background:
        hard_errors.append(msg)
    else:
        advisories.append(msg)


def _inspect_layer_coverage(
    *,
    scene_id: str,
    layer: SceneryLayerModel,
    image_path: Path,
    viewport_w: float,
    viewport_h: float,
    world_w: float,
    world_h: float,
    hard_errors: list[str],
    advisories: list[str],
) -> None:
    """Inspect a single parallax layer's image dimensions against camera scroll bounds."""
    try:
        with Image.open(image_path) as img:
            tex_w, tex_h = img.size
    except OSError as exc:
        if layer.z_index < 0 and layer.visible_if is None:
            hard_errors.append(f"{scene_id}: layer '{layer.id}' image '{layer.image}' unreadable: {exc}")
        return

    scaled_w, scaled_h = calculate_parallax_layer_size(
        texture_width=float(tex_w),
        texture_height=float(tex_h),
        target_height=world_h,
        scale_x=layer.scale_x,
        scale_y=layer.scale_y,
    )

    travel_x = max(0.0, world_w - viewport_w)
    if not layer.repeat_x:
        _evaluate_axis_coverage(
            scene_id=scene_id,
            layer=layer,
            check=_AxisCoverageCheck(
                axis="x",
                scaled_extent=scaled_w,
                offset=layer.offset_x,
                scroll_factor=layer.scroll_factor_x,
                viewport_extent=viewport_w,
                world_extent=world_w,
                travel=travel_x,
            ),
            hard_errors=hard_errors,
            advisories=advisories,
        )

    travel_y = max(0.0, world_h - viewport_h)
    if not layer.repeat_y and travel_y > 0.0:
        _evaluate_axis_coverage(
            scene_id=scene_id,
            layer=layer,
            check=_AxisCoverageCheck(
                axis="y",
                scaled_extent=scaled_h,
                offset=layer.offset_y,
                scroll_factor=layer.scroll_factor_y,
                viewport_extent=viewport_h,
                world_extent=world_h,
                travel=travel_y,
            ),
            hard_errors=hard_errors,
            advisories=advisories,
        )


def _inspect_scene_parallax(
    *,
    config: PACGameConfig,
    scene: SceneModel,
    scene_id: str,
    bundle_dir: Path,
    hard_errors: list[str],
    advisories: list[str],
) -> None:
    """Inspect all parallax layers of a single loaded SceneModel."""
    if not scene.scenery.layers:
        return

    viewport_w = float(config.resolution.virtual_width)
    viewport_h = float(config.resolution.virtual_height)
    world_w = float(scene.scenery.world_bounds.width) if scene.scenery.world_bounds is not None else viewport_w
    world_h = float(scene.scenery.world_bounds.height) if scene.scenery.world_bounds is not None else viewport_h

    for layer in scene.scenery.layers:
        if layer.repeat_x and layer.repeat_y:
            continue
        try:
            resolved = config.resolve_scene_asset_path(
                asset_path=layer.image,
                scene_bundle_dir=bundle_dir,
            )
        except ValueError:
            continue
        if not resolved.is_file():
            continue

        _inspect_layer_coverage(
            scene_id=scene_id,
            layer=layer,
            image_path=resolved,
            viewport_w=viewport_w,
            viewport_h=viewport_h,
            world_w=world_w,
            world_h=world_h,
            hard_errors=hard_errors,
            advisories=advisories,
        )


def _collect_parallax_coverage_findings(*, config: PACGameConfig) -> tuple[list[str], list[str]]:
    """Collect hard background errors and foreground/offset/conditional advisories across all Scene Bundles."""
    hard_errors: list[str] = []
    advisories: list[str] = []

    bundles = SceneLoader.discover_scene_bundles(scenes_path=config.scenes_dir)
    for bundle in bundles:
        scene = SceneLoader.load_scene_from_file(path=bundle.scene_file)
        _inspect_scene_parallax(
            config=config,
            scene=scene,
            scene_id=bundle.scene_id,
            bundle_dir=bundle.bundle_dir,
            hard_errors=hard_errors,
            advisories=advisories,
        )
    return hard_errors, advisories


def validate_parallax_layer_coverage(*, config: PACGameConfig) -> None:
    """Validate that full-span background parallax layers cover the camera scroll span (DOC-PRX-001).

    Checks all discovered Scene Bundles' non-repeating background layers (``z_index < 0``,
    ``visible_if is None``, zero axis offset) using Pillow image dimensions and canonical
    ``calculate_parallax_layer_size`` scaling.

    Args:
        config: Loaded PACGameConfig instance for the game project.

    Raises:
        FileNotFoundError: If ``config.scenes_dir`` does not exist.
        AssertionError: If one or more full-span background parallax layers do not cover
            the required camera scroll span.
    """
    if not config.scenes_dir.is_dir():
        msg = f"Scenes directory not found: {config.scenes_dir}"
        raise FileNotFoundError(msg)

    hard_errors, _ = _collect_parallax_coverage_findings(config=config)
    if hard_errors:
        msg = "Parallax layer coverage validation failed (DOC-PRX-001):\n  - " + "\n  - ".join(hard_errors)
        raise AssertionError(msg)


def check_parallax_layer_coverage_advisories(*, config: PACGameConfig) -> list[str]:
    """Emit non-blocking advisories for foreground, offset, or conditional parallax layer gaps (ADV-PRX-001).

    Args:
        config: Loaded PACGameConfig instance for the game project.

    Returns:
        List of human-readable advisory finding strings.
    """
    if not config.scenes_dir.is_dir():
        return []

    _, advisories = _collect_parallax_coverage_findings(config=config)
    if advisories:
        details = "\n  - ".join(advisories)
        warnings.warn(
            message=(
                f"[ADV-PRX-001] Foreground, offset, or conditional parallax layers do not span full camera scroll:\n"
                f"  - {details}"
            ),
            category=PACContentAdvisoryWarning,
            stacklevel=2,
        )
    return advisories
