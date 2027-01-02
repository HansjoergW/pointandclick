"""End-to-End tests for UC-FW-004: Multi-Layer Scene Rendering, Parallax, Perspective Scaling & Sprites."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from tests.functional.e2e.pacframework.support.gameplay_driver import GameplayAppDriver
from tests.functional.e2e.pacframework.support.synthetic_game_fixture import (
    patch_scene_in_sandbox,
    write_ink_story_in_sandbox,
)


def _build_visibility_ink_story() -> dict[str, Any]:
    """Build a minimal compiled Ink v21 story with a toggleable conditional visibility flag."""
    return {
        "inkVersion": 21,
        "root": [
            [["done", {"#n": "g-0"}], None],
            "done",
            {
                "global decl": [
                    "ev",
                    False,
                    {"VAR=": "flag_banner_visible"},
                    "/ev",
                    "end",
                    None,
                ],
            },
        ],
        "listDefs": {},
    }


def _patch_rendering_scene(scene_data: dict[str, Any]) -> None:
    """Inject tiling parallax/foreground layers, conditional drawable, and moving_image drawable."""
    scenery = scene_data.setdefault("scenery", {})
    layers = scenery.setdefault("layers", [])
    layers.extend(
        [
            {
                "id": "parallax_backdrop",
                "image": "backgrounds/bg_scene_secondary.png",
                "z_index": -5,
                "scroll_factor_x": 0.5,
                "scroll_factor_y": 0.5,
                "scale_x": 1.5,
                "scale_y": 0.5,
                "repeat_x": True,
                "repeat_y": True,
            },
            {
                "id": "foreground_overlay",
                "image": "backgrounds/fg_scene_primary.png",
                "z_index": 5,
                "scroll_factor_x": 1.1,
                "scroll_factor_y": 1.0,
            },
        ]
    )
    drawings = scenery.setdefault("drawings", [])
    drawings.extend(
        [
            {
                "id": "conditional_banner",
                "type": "static_img_object",
                "image": "objects/static_box.png",
                "visible_if": "flag_banner_visible",
                "anchor_offset_y": 0,
                "drawbox": [[120, 90], [160, 150]],
            },
            {
                "id": "drifting_cloud",
                "type": "moving_image",
                "image": "objects/static_box.png",
                "width": 32,
                "height": 20,
                "scale": 1.0,
                "speed": 40.0,
                "anchor_offset_y": 0,
                "movement": {
                    "type": "patrol",
                    "waypoints": [[100, 260], [300, 260]],
                    "mode": "loop",
                },
            },
        ]
    )


def _prepare_object_sheet_sandbox(*, assets_dir: Path) -> Path:
    """Create a synthetic Object-Sheet Manifest in the sandbox and clear the texture cache."""
    import yaml

    from pacframework.rendering.object_sheet import clear_object_sheet_texture_cache

    clear_object_sheet_texture_cache()
    manifest_path = assets_dir / "objects" / "props_sheet.yaml"
    manifest_path.write_text(
        yaml.safe_dump(
            {
                "sheet_id": "props_sheet",
                "image": "static_box.png",
                "objects": {
                    "crate_part": {"x": 0, "y": 0, "width": 16, "height": 16},
                    "sign_part": {"x": 8, "y": 4, "width": 12, "height": 12},
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return manifest_path


def _verify_object_sheet_step(*, driver: GameplayAppDriver, manifest_path: Path, assets_dir: Path) -> None:
    """Verify Object-Sheet static/moving drawables render and unknown object_id fails cleanly."""
    from pacframework.exceptions import InvalidAssetManifestError
    from pacframework.rendering.object_sheet import resolve_object_sheet_region

    visible_ids = driver.get_visible_drawable_ids()
    assert "sheet_crate" in visible_ids
    assert "sheet_sign_mover" in visible_ids
    sheet_mover_before = driver.get_entity_position(entity_id="sheet_sign_mover")
    driver.advance_frames(count=20)
    driver.render_frame()
    assert driver.get_entity_position(entity_id="sheet_sign_mover").x != sheet_mover_before.x
    with pytest.raises(InvalidAssetManifestError):
        resolve_object_sheet_region(manifest_path=manifest_path, object_id="nonexistent_prop", assets_path=assets_dir)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
def test_scene_rendering_parallax_perspective_and_sprites(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-004: Headless render_frame(), parallax/tiling, Y-depth sort, visible_if, scale clamping, moving_image."""
    assets_dir, make_driver = gameplay_driver_factory
    write_ink_story_in_sandbox(assets_dir=assets_dir, story_payload=_build_visibility_ink_story())
    manifest_path = _prepare_object_sheet_sandbox(assets_dir=assets_dir)

    def _patch_with_object_sheets(scene_data: dict[str, Any]) -> None:
        _patch_rendering_scene(scene_data)
        scene_data.setdefault("scenery", {}).setdefault("drawings", []).extend(
            [
                {
                    "id": "sheet_crate",
                    "type": "static_img_object",
                    "image": "objects/props_sheet.yaml",
                    "object_id": "crate_part",
                    "anchor_offset_y": 0,
                    "drawbox": [[140, 80], [156, 96]],
                },
                {
                    "id": "sheet_sign_mover",
                    "type": "moving_image",
                    "image": "objects/props_sheet.yaml",
                    "object_id": "sign_part",
                    "width": 12,
                    "height": 12,
                    "speed": 40.0,
                    "movement": {"type": "patrol", "waypoints": [[80, 200], [180, 200]], "mode": "loop"},
                },
            ]
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_with_object_sheets)
    driver = make_driver(starting_scene="scene_primary")

    driver.step(
        "Step 1: Execute headless render_frame() and verify scaled parallax layer + near-horizon scale clamping"
    )
    driver.advance_frames(count=1)
    driver.render_frame()
    scale_x, scale_y, repeat_y = driver.get_parallax_layer_scale(layer_id="parallax_backdrop")
    assert scale_x == pytest.approx(1.5)
    assert scale_y == pytest.approx(0.5)
    assert repeat_y is True
    near_scale = driver.get_player_scale()
    assert 0.7 <= near_scale <= 1.5
    assert near_scale == pytest.approx(1.5, abs=0.05)
    assert driver.get_player_action().startswith(("idle", "wait"))

    driver.step("Step 2: Verify visible_if conditional drawable toggles when Ink variable flips")
    assert "conditional_banner" not in driver.get_visible_drawable_ids()
    driver.platform.set_ink_variable(name="flag_banner_visible", value=True)
    driver.render_frame()
    sorted_ids = driver.get_visible_drawable_ids()
    assert "conditional_banner" in sorted_ids
    assert sorted_ids.index("stationary_entity_1") < sorted_ids.index("pickup_entity")

    driver.step("Step 3: Walk player to far horizon (190, 114) and verify directional walk_* and scale clamping to 0.7")
    driver.click_world(x=190.0, y=114.0)
    assert driver.is_player_moving is True
    assert driver.get_player_action().startswith("walk")
    driver.advance_until(predicate=lambda d: not d.is_player_moving, timeout_s=8.0)
    driver.render_frame()
    far_scale = driver.get_player_scale()
    assert 0.7 <= far_scale <= 1.5
    assert far_scale < near_scale
    assert far_scale == pytest.approx(0.7, abs=0.08)
    assert driver.get_player_action().startswith(("idle", "wait"))

    driver.step("Step 4: Advance 30 frames and verify moving_image moves while stationary_entity_1 stays anchored")
    cloud_before = driver.get_entity_position(entity_id="drifting_cloud")
    driver.advance_frames(count=30)
    driver.render_frame()
    cloud_after = driver.get_entity_position(entity_id="drifting_cloud")
    assert cloud_after.x != cloud_before.x
    assert driver.get_entity_position(entity_id="stationary_entity_1").x == 275.0

    driver.step("Step 5: Verify Object-Sheet static and moving drawables render and unknown object_id fails cleanly")
    _verify_object_sheet_step(driver=driver, manifest_path=manifest_path, assets_dir=assets_dir)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-004", hash="6b493")
def test_scene_global_perspective_scaling_inheritance_override_and_disable(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-004: Scene-level scenery.perspective_scaling inherited by Player & drawables with override/disable."""
    assets_dir, make_driver = gameplay_driver_factory

    def _patch_global_perspective(scene_data: dict[str, Any]) -> None:
        scene_data.setdefault("player", {}).pop("perspective_scaling", None)
        scenery = scene_data.setdefault("scenery", {})
        scenery["perspective_scaling"] = {"y_near": 60, "scale_near": 1.6, "y_far": 260, "scale_far": 0.6}
        scenery.setdefault("drawings", []).extend(
            [
                {
                    "id": "mover_inherit",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "width": 20,
                    "height": 20,
                    "scale": 1.0,
                    "speed": 10.0,
                    "movement": {"type": "patrol", "waypoints": [[100, 160], [200, 160]], "mode": "loop"},
                },
                {
                    "id": "mover_override",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "width": 20,
                    "height": 20,
                    "speed": 10.0,
                    "perspective_scaling": {"y_near": 60, "scale_near": 0.9, "y_far": 260, "scale_far": 0.3},
                    "movement": {"type": "patrol", "waypoints": [[100, 160], [200, 160]], "mode": "loop"},
                },
                {
                    "id": "mover_disabled",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "width": 15,
                    "height": 15,
                    "speed": 10.0,
                    "is_inheriting_perspective": False,
                    "movement": {"type": "patrol", "waypoints": [[100, 160], [200, 160]], "mode": "loop"},
                },
            ]
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_global_perspective)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Verify Player inherits scene.scenery.perspective_scaling when player override is omitted")
    driver.advance_frames(count=1)
    driver.render_frame()
    assert driver.get_player_scale() == pytest.approx(1.6, abs=0.05)

    driver.step("Step 2: Verify moving drawables inherit, override, and disable scene global perspective scaling")
    assert driver.get_entity_scale(entity_id="mover_inherit") == pytest.approx(1.1, abs=0.05)
    assert driver.get_entity_scale(entity_id="mover_override") == pytest.approx(0.6, abs=0.05)
    assert driver.get_entity_scale(entity_id="mover_disabled") == pytest.approx(1.0, abs=0.01)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-005", hash="1b46a")
def test_e2e_fw_static_and_moving_drawable_load_time_flip(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """Verify static and moving drawables load flipped Arcade textures strictly at load time."""
    from pacframework.rendering.object_sheet import clear_object_sheet_texture_cache

    clear_object_sheet_texture_cache()
    assets_dir, make_driver = gameplay_driver_factory

    def _patch_flipped_drawables(scene_data: dict[str, Any]) -> None:
        scene_data["scenery"].setdefault("drawings", []).extend(
            [
                {
                    "id": "flipped_crate",
                    "type": "static_img_object",
                    "image": "objects/static_box.png",
                    "flip_x": True,
                    "flip_y": False,
                    "drawbox": {"bottom_left": [40, 40], "top_right": [80, 80]},
                },
                {
                    "id": "flipped_mover",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "flip_x": False,
                    "flip_y": True,
                    "width": 20,
                    "height": 20,
                    "scale": 1.0,
                    "speed": 10.0,
                    "movement": {"type": "patrol", "waypoints": [[100, 120], [160, 120]], "mode": "loop"},
                },
            ]
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_flipped_drawables)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Render scene frame to trigger load-time texture loading for flipped drawables")
    driver.advance_frames(count=1)
    driver.render_frame()

    driver.step("Step 2: Verify static and moving drawables hold UV-mirrored Arcade textures")
    sx, sy, s_order = driver.get_drawable_flip_state(drawing_id="flipped_crate")
    mx, my, m_order = driver.get_drawable_flip_state(drawing_id="flipped_mover")

    assert sx is True
    assert sy is False
    assert s_order == (1, 0, 3, 2)

    assert mx is False
    assert my is True
    assert m_order == (2, 3, 0, 1)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-006", hash="76ca5")
def test_e2e_fw_per_scene_player_and_drawable_draw_shadow_defaults(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """Verify default draw_shadow=False and per-scene player.draw_shadow=True opt-in."""
    assets_dir, make_driver = gameplay_driver_factory

    def _patch_default_shadow_drawables(scene_data: dict[str, Any]) -> None:
        scene_data["scenery"].setdefault("drawings", []).extend(
            [
                {
                    "id": "mover_default_shadow",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "width": 20,
                    "height": 20,
                    "scale": 1.0,
                    "speed": 10.0,
                    "movement": {"type": "patrol", "waypoints": [[100, 120], [160, 120]], "mode": "loop"},
                },
                {
                    "id": "mover_opt_in_shadow",
                    "type": "moving_image",
                    "image": "objects/static_box.png",
                    "draw_shadow": True,
                    "width": 20,
                    "height": 20,
                    "scale": 1.0,
                    "speed": 10.0,
                    "movement": {"type": "patrol", "waypoints": [[120, 120], [180, 120]], "mode": "loop"},
                },
            ]
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_default_shadow_drawables)
    driver_default = make_driver(starting_scene="scene_primary")

    driver_default.step("Step 1: Verify player and drawables default to draw_shadow=False unless opted in")
    driver_default.advance_frames(count=1)
    driver_default.render_frame()
    assert driver_default.get_player_draw_shadow() is False
    assert driver_default.get_entity_draw_shadow(entity_id="mover_default_shadow") is False
    assert driver_default.get_entity_draw_shadow(entity_id="mover_opt_in_shadow") is True

    def _patch_player_shadow_true(scene_data: dict[str, Any]) -> None:
        scene_data["player"]["draw_shadow"] = True

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_player_shadow_true)
    driver_shadow = make_driver(starting_scene="scene_primary")

    driver_shadow.step("Step 2: Verify per-scene player.draw_shadow=True applies on scene load")
    driver_shadow.advance_frames(count=1)
    driver_shadow.render_frame()
    assert driver_shadow.get_player_draw_shadow() is True


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_e2e_fw_sprite_manifest_defaults_and_scene_override_precedence(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-004: Verify Sprite-Sheet Manifest defaults inheritance and explicit scene override precedence."""
    import json

    import yaml

    assets_dir, make_driver = gameplay_driver_factory

    # Inject defaults block into player (.yaml) and patrol_sprite (.json) manifests
    player_yaml = assets_dir / "sprites/player/player.yaml"
    player_data = yaml.safe_load(player_yaml.read_text(encoding="utf-8"))
    player_data["defaults"] = {"draw_shadow": True, "anchor_offset_y": 10, "elevation": 18}
    player_yaml.write_text(yaml.safe_dump(player_data, sort_keys=False), encoding="utf-8", newline="\n")

    patrol_json = assets_dir / "sprites/animated/patrol_sprite.json"
    patrol_data = json.loads(patrol_json.read_text(encoding="utf-8"))
    patrol_data["defaults"] = {"draw_shadow": True, "anchor_offset_y": 6, "elevation": 42}
    patrol_json.write_text(json.dumps(patrol_data, indent=2), encoding="utf-8", newline="\n")

    def _add_inherited_sprite(scene_data: dict[str, Any]) -> None:
        scene_data["scenery"].setdefault("drawings", []).append(
            {
                "id": "npc_manifest_inherited",
                "type": "animated_sprite",
                "image": "sprites/animated/patrol_sprite.json",
                "movement": {"type": "stationary", "position": [220, 140], "action": "wait"},
            }
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_add_inherited_sprite)
    driver_inh = make_driver(starting_scene="scene_primary")
    driver_inh.step("Step 1: Verify Player and animated_sprite inherit Sprite-Sheet Manifest defaults")
    driver_inh.advance_frames(count=1)
    driver_inh.render_frame()
    assert driver_inh.get_player_draw_shadow() is True
    assert driver_inh.get_player_visual_offsets() == (10.0, 18.0)
    assert driver_inh.get_entity_draw_shadow(entity_id="npc_manifest_inherited") is True
    assert driver_inh.get_entity_visual_offsets(entity_id="npc_manifest_inherited") == (6.0, 42.0)

    def _apply_explicit_overrides(scene_data: dict[str, Any]) -> None:
        scene_data["player"]["draw_shadow"] = False
        scene_data["player"]["anchor_offset_y"] = 0
        scene_data["player"]["elevation"] = 0
        for d in scene_data["scenery"]["drawings"]:
            if d.get("id") == "npc_manifest_inherited":
                d["draw_shadow"] = False
                d["anchor_offset_y"] = 0
                d["elevation"] = 0

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_apply_explicit_overrides)
    driver_ovr = make_driver(starting_scene="scene_primary")
    driver_ovr.step("Step 2: Verify explicit scene False/0 overrides supersede manifest defaults")
    driver_ovr.advance_frames(count=1)
    driver_ovr.render_frame()
    assert driver_ovr.get_player_draw_shadow() is False
    assert driver_ovr.get_player_visual_offsets() == (0.0, 0.0)
    assert driver_ovr.get_entity_draw_shadow(entity_id="npc_manifest_inherited") is False
    assert driver_ovr.get_entity_visual_offsets(entity_id="npc_manifest_inherited") == (0.0, 0.0)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-004")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-001", hash="2641b")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-005", hash="1fe93")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-007", hash="447c0")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-006-C-005", hash="44d08")
def test_e2e_fw_static_image_elevation_preserves_ground_pivot(
    gameplay_driver_factory: tuple[Path, Callable[..., GameplayAppDriver]],
) -> None:
    """UC-FW-004: Static image bottom-center position, non-uniform integer width/height, and elevation invariance."""
    assets_dir, make_driver = gameplay_driver_factory

    def _patch_elevated_static(scene_data: dict[str, Any]) -> None:
        scene_data["scenery"].setdefault("drawings", []).append(
            {
                "id": "elevated_sign",
                "type": "static_img_object",
                "image": "objects/static_box.png",
                "position": [120, 58],
                "width": 60,
                "height": 40,
                "anchor_offset_y": 8,
                "elevation": 30,
            }
        )

    patch_scene_in_sandbox(assets_dir=assets_dir, scene_id="scene_primary", patcher=_patch_elevated_static)
    driver = make_driver(starting_scene="scene_primary")

    driver.step("Step 1: Render scene and verify static_img_object ground pivot equals round(position.y)")
    driver.advance_frames(count=1)
    driver.render_frame()
    assert driver.get_entity_visual_offsets(entity_id="elevated_sign") == (8.0, 30.0)
    assert driver.get_entity_ground_pivot(entity_id="elevated_sign") == 58
