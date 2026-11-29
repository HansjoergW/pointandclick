from unittest.mock import Mock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import Entity
from pacframework.core.scene.scene_manager import SceneManager

SCENES_PATH = SUPPORT_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = SUPPORT_RESOURCES_DIR


class TestSceneManager:
    """Tests for the SceneManager."""

    @pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-003", hash="fdfaf")
    def test_load_scene(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")
        assert scene.id == "scene_primary"
        assert len(scene.hotspots) == 4

        # Verify drawings are loaded
        assert len(scene.scenery.drawings) == 8
        drawing = scene.scenery.drawings[0]
        assert drawing.draw_type == "static_img_object"
        assert drawing.image == "objects/static_box.png"
        assert drawing.drawbox is not None
        assert drawing.drawbox.bottom_left.y == 65
        assert drawing.drawbox.top_right.x == 270
        assert drawing.drawbox.top_right.y == 213
        assert drawing.ground_offset == 0

    def test_point_in_walkbox(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")
        walkbox = scene.player.walkbox
        cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.is_walkable(position=Point(x=cx, y=cy)) is True
        assert sm.is_walkable(position=Point(x=cx, y=cy + 300)) is False

    @pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-001-C-002", hash="06a9f")
    def test_hotspot_detection(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")

        npc = Entity(position=Point(x=390.0, y=80.0), radius=16.0)
        sm.register_entity(entity_id="npc_character", entity=npc)

        npc_hs = next(hs for hs in scene.hotspots if hs.id == "npc_character")
        if npc_hs.polygon:
            poly = npc_hs.polygon
            cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + npc.x
            cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + npc.y
        else:
            cx = npc.x
            cy = npc.y + npc.radius * 2.0

        hotspot = sm.get_hotspot_at(position=Point(x=cx, y=cy))
        assert hotspot is not None
        assert hotspot.id == "npc_character"

        walkbox = scene.player.walkbox
        w_cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        w_cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.get_hotspot_at(position=Point(x=w_cx, y=w_cy)) is None

    def test_get_active_obstacles(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")
        # Add drawing with blocks_movement
        scene.scenery.drawings[0].blocks_movement = True
        obstacles = sm.get_active_obstacles()
        assert len(obstacles) == 1
        assert len(obstacles[0].vertices) == 4

        # Drawing with entity
        mock_entity = Mock()
        mock_entity.x = 200.0
        mock_entity.y = 100.0
        mock_entity.radius = 15.0
        mock_entity.get_ground_pivot.return_value = 100
        sm.register_entity(entity_id="ent_blocker", entity=mock_entity)
        scene.scenery.drawings[1].id = "ent_blocker"
        scene.scenery.drawings[1].blocks_movement = True
        scene.scenery.drawings[1].drawbox = None
        obstacles2 = sm.get_active_obstacles()
        assert len(obstacles2) == 2
