from pathlib import Path
from unittest.mock import Mock

import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR, SUPPORT_SCENES_DIR

from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.entities import Entity
from pacframework.core.scene.models import WalkboxModel
from pacframework.core.scene.scene_manager import SceneManager

SCENES_PATH = SUPPORT_SCENES_DIR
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
        assert drawing.anchor_offset_y is None
        assert drawing.elevation is None

    def test_point_in_walkbox(self):
        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")
        walkbox = scene.player.walkboxes[0].polygon
        cx = sum(p.x for p in walkbox.vertices) / len(walkbox.vertices)
        cy = sum(p.y for p in walkbox.vertices) / len(walkbox.vertices)
        assert sm.is_walkable(position=Point(x=cx, y=cy)) is True
        assert sm.is_walkable(position=Point(x=cx, y=cy + 300)) is False

    @pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-004", hash="64889")
    def test_get_active_walkboxes_filters_by_enabled_if(self) -> None:
        """SceneManager.get_active_walkboxes evaluates enabled_if via condition_evaluator."""
        flags = {"bridge_open": False}
        sm = SceneManager(
            scenes_path=SCENES_PATH,
            assets_path=ASSETS_PATH,
            condition_evaluator=lambda name: flags.get(name, False),
        )
        scene = sm.load_scene(scene_id="scene_primary")
        scene.player.walkboxes.append(
            WalkboxModel(
                id="bridge",
                polygon=PixelPolygon(
                    vertices=[
                        PixelPoint(x=700, y=30),
                        PixelPoint(x=800, y=30),
                        PixelPoint(x=800, y=80),
                        PixelPoint(x=700, y=80),
                    ]
                ),
                enabled_if="bridge_open",
            )
        )

        active_before = sm.get_active_walkboxes()
        assert active_before is not None
        assert len(active_before) == 1
        assert sm.is_walkable(position=Point(x=750, y=50)) is False

        flags["bridge_open"] = True
        active_after = sm.get_active_walkboxes()
        assert active_after is not None
        assert len(active_after) == 2
        assert sm.is_walkable(position=Point(x=750, y=50)) is True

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

        walkbox = scene.player.walkboxes[0].polygon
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

    def test_load_scene_tracks_current_scene_bundle_dir(self, tmp_path: Path) -> None:
        """SceneManager stores current_scene_bundle_dir for both bundle loads and staged overrides."""
        scenes_dir = tmp_path / "assets" / "scenes"
        bundle_dir = scenes_dir / "noir" / "room_a"
        bundle_dir.mkdir(parents=True)
        scene_file = bundle_dir / "scene.yaml"
        scene_file.write_text(
            "id: room_a\ntitle: Room A\nplayer:\n  start_point: [10, 10]\n"
            "  walkboxes:\n    - id: main\n      polygon: [[0, 0], [100, 0], [100, 100], [0, 100]]\n"
            "scenery: {}\nhotspots: []\n",
            encoding="utf-8",
        )

        sm = SceneManager(scenes_path=scenes_dir, assets_path=tmp_path / "assets")
        sm.load_scene(scene_id="room_a")
        assert sm.current_scene_bundle_dir == bundle_dir.resolve()

        # Staged file outside scenes_dir resolves bundle_dir by scene.id when explicit bundle_dir is omitted
        staged = tmp_path / ".pac" / "staging" / "staged_scene.yaml"
        staged.parent.mkdir(parents=True)
        staged.write_text(scene_file.read_text(encoding="utf-8"), encoding="utf-8")
        sm.load_scene_from_file(path=staged)
        assert sm.current_scene_bundle_dir == bundle_dir.resolve()

        # Explicit bundle_dir override takes precedence
        explicit_bundle = tmp_path / "custom_bundle"
        explicit_bundle.mkdir()
        sm.load_scene_from_file(path=staged, bundle_dir=explicit_bundle)
        assert sm.current_scene_bundle_dir == explicit_bundle.resolve()

    def test_static_image_elevation_keeps_obstacle_ground_pivot_and_shifts_hitbox(self) -> None:
        """Verify static_image elevation does not shift obstacle ground pivot and shifts fallback drawbox hitbox."""
        from pacframework.core.interactions.models import EmbeddedHotspotModel
        from pacframework.core.navigation.pixel_geometry import PixelBoundingBox
        from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

        sm = SceneManager(scenes_path=SCENES_PATH, assets_path=ASSETS_PATH)
        scene = sm.load_scene(scene_id="scene_primary")
        drawing = StaticImageDrawingModel(
            id="floating_sign",
            type="static_img_object",
            image="assets/objects/sign.png",
            drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=140, y=90)),
            anchor_offset_y=8,
            elevation=50,
            blocks_movement=True,
            obstacle_depth_y=20,
            hotspot=EmbeddedHotspotModel(enabled=True, actions={"look": "inspect_sign"}),
        )
        scene.scenery.drawings = [drawing]

        obstacles = sm.get_active_obstacles()
        assert len(obstacles) == 1
        # Ground pivot must be 50 + 8 = 58 (unaffected by elevation=50); depth_y=20 -> y in [48, 68]
        ys = [pt.y for pt in obstacles[0].vertices]
        assert min(ys) == pytest.approx(48.0)
        assert max(ys) == pytest.approx(68.0)

        # Fallback drawbox hitbox must be shifted vertically by +elevation (+50) -> y in [100, 140]
        assert sm._check_drawing_hotspot(drawing=drawing, target_point=Point(x=120.0, y=60.0)) is None
        hit = sm._check_drawing_hotspot(drawing=drawing, target_point=Point(x=120.0, y=120.0))
        assert hit is not None
        assert hit.id == "floating_sign"
