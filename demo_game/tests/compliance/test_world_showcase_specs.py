"""Declarative world and playflow showcase verification tests for demo_game."""

from __future__ import annotations

from pathlib import Path

import pytest

from pacframework.core.engine.game_config import PACGameConfig
from pacframework.core.inventory.inventory_manager import InventoryManager
from pacframework.core.json.loader import SceneLoader
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-002-C-003", hash="10d37")
@pytest.mark.feature("F-GAME-WORLD-SHOWCASE-004", hash="50e0b")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-004-C-001", hash="0c5bb")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-004-C-002", hash="9d96e")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-004-C-003", hash="4e719")
def test_room_street_geometry_layering_and_perspective(pac_game_config: PACGameConfig) -> None:
    """Verify room_street layering, 8-vertex walkbox, blocking lanterns, and perspective scaling."""
    scene = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_street")

    assert scene.scenery.background_image is not None
    assert scene.scenery.foreground_image is not None
    assert len(scene.player.walkboxes[0].polygon.vertices) == 8

    blocking_ids = {d.id for d in scene.scenery.drawings if d.blocks_movement}
    assert {"lantern_1", "lantern_2"}.issubset(blocking_ids)
    assert scene.player.perspective_scaling is not None


@pytest.mark.feature("F-GAME-WORLD-SHOWCASE-003", hash="c5bc1")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-003-C-001", hash="1bc6d")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-003-C-002", hash="396ca")
def test_room_wide_street_parallax_and_world_bounds(pac_game_config: PACGameConfig) -> None:
    """Verify room_wide_street 1920x360 world bounds and multi-layer parallax scenery."""
    scene = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_wide_street")

    assert scene.scenery.world_bounds is not None
    assert scene.scenery.world_bounds.width == 1920
    assert scene.scenery.world_bounds.height == 360
    assert len(scene.scenery.layers) >= 3


@pytest.mark.feature("F-GAME-WORLD-SHOWCASE-005", hash="a761d")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-005-C-001", hash="24e4a")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-005-C-002", hash="41d68")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-005-C-003", hash="cf597")
@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-001-C-002", hash="7b297")
def test_showcase_animated_drawables_controllers_and_entity_hotspots(pac_game_config: PACGameConfig) -> None:
    """Verify animated manifests, autonomous movement controllers, visible_if, and entity hotspots."""
    street = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_street")
    alley = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_alley")

    assert pac_game_config.player_sprite.is_file()
    drawing_by_id = {d.id: d for d in street.scenery.drawings if d.id is not None}
    assert "old_man" in drawing_by_id
    assert "bat" in drawing_by_id
    assert "gem_ring" in drawing_by_id
    assert drawing_by_id["gem_ring"].visible_if == "!has_item_gem_ring"

    movement_types = {
        d.movement.movement_type
        for d in street.scenery.drawings + alley.scenery.drawings
        if isinstance(d, AnimatedSpriteDrawingModel) and d.movement is not None
    }
    assert {"patrol", "ellipse", "stationary"}.issubset(movement_types)

    assert drawing_by_id["old_man"].hotspot is not None
    assert drawing_by_id["gem_ring"].hotspot is not None
    assert street.player.draw_shadow is True
    old_man = drawing_by_id["old_man"]
    bat = drawing_by_id["bat"]
    assert isinstance(old_man, AnimatedSpriteDrawingModel)
    assert old_man.draw_shadow is True
    assert isinstance(bat, AnimatedSpriteDrawingModel)
    assert bat.draw_shadow is False


@pytest.mark.feature("F-GAME-WORLD-SHOWCASE-006", hash="be30b")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-006-C-001", hash="d4bca")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-006-C-002", hash="b7df0")
@pytest.mark.constraint("F-GAME-WORLD-SHOWCASE-006-C-003", hash="2d89d")
def test_showcase_audio_buses_tracks_and_emitters(pac_game_config: PACGameConfig) -> None:
    """Verify 6 audio buses in config, scene music declarations, and wide street spatial emitters."""
    audio_cfg = pac_game_config.audio
    assert audio_cfg is not None
    for volume in (
        audio_cfg.master_volume,
        audio_cfg.music_volume,
        audio_cfg.ambience_volume,
        audio_cfg.sfx_volume,
        audio_cfg.ui_volume,
        audio_cfg.voice_volume,
    ):
        assert 0.0 <= volume <= 1.0

    street = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_street")
    alley = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_alley")
    wide = SceneLoader.load_scene(scenes_path=pac_game_config.scenes_dir, scene_id="room_wide_street")

    assert street.audio is not None
    assert street.audio.music is not None
    assert alley.audio is not None
    assert alley.audio.music is not None
    assert wide.audio is not None
    assert len(wide.audio.emitters) >= 2
    assert all(em.attenuation_model == "smoothstep" and em.enable_panning for em in wide.audio.emitters)


@pytest.mark.constraint("F-GAME-PLAYFLOW-SHOWCASE-002-C-001", hash="6ff18")
def test_showcase_inventory_items_catalog(pac_game_config: PACGameConfig, pac_game_root: Path) -> None:
    """Verify items.yaml defines the three canonical showcase Inventory Items."""
    inv = InventoryManager(items_file=pac_game_config.items_file)
    assert {"item.key", "item.small_key", "item.gem_ring"}.issubset(set(inv.item_db.keys()))
    assert pac_game_root.is_dir()
