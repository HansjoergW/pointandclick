from pathlib import Path
from unittest.mock import Mock

from pacframework.core.scene.scene_manager import SceneManager

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
SCENES_PATH = TEST_RESOURCES_DIR / "data" / "scenes"
ASSETS_PATH = TEST_RESOURCES_DIR


class TestSceneManager:
    """Tests for the SceneManager."""

    def test_load_scene(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")
        assert scene.id == "room_street"
        assert len(scene.hotspots) == 4

        # Verify drawings are loaded
        assert len(scene.scenery.drawings) == 8
        drawing = scene.scenery.drawings[0]
        assert drawing.draw_type == "static_img_object"
        assert drawing.image == "assets/objects/lantern.png"
        assert drawing.drawbox.bottom_left.y == 65
        assert drawing.drawbox.top_right.x == 270
        assert drawing.drawbox.top_right.y == 213
        assert drawing.ground_offset == 0

    def test_point_in_walkbox(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")
        walkbox = scene.player.walkbox
        cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.is_walkable(cx, cy) is True
        assert sm.is_walkable(cx, cy + 300) is False

    def test_hotspot_detection(self):
        sm = SceneManager(SCENES_PATH, ASSETS_PATH)
        scene = sm.load_scene("room_street")

        mock_old_man = Mock()
        mock_old_man.x = 390.0
        mock_old_man.y = 80.0
        mock_old_man.radius = 16.0
        sm.register_entity("old_man", mock_old_man)

        old_man_hs = next(hs for hs in scene.hotspots if hs.id == "old_man")
        if old_man_hs.polygon:
            poly = old_man_hs.polygon
            cx = sum(p.x for p in poly.vertices) / len(poly.vertices) + mock_old_man.x
            cy = sum(p.y for p in poly.vertices) / len(poly.vertices) + mock_old_man.y
        else:
            cx = mock_old_man.x
            cy = mock_old_man.y + mock_old_man.radius * 2.0

        hotspot = sm.get_hotspot_at(cx, cy)
        assert hotspot is not None
        assert hotspot.id == "old_man"

        walkbox = scene.player.walkbox
        w_cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        w_cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.get_hotspot_at(w_cx, w_cy) is None
