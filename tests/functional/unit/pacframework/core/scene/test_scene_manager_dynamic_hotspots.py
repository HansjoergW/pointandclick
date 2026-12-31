import pytest

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig, PatrolMovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.scene.entities import MovingEntity
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryModel,
    WalkboxModel,
)
from pacframework.core.scene.scene_manager import SceneManager
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-001-C-003", hash="2ecb1")
def test_dynamic_hotspot_movement():
    # 1. Setup a mock SceneModel
    waypoints = [PixelPoint(x=390, y=80), PixelPoint(x=230, y=80)]
    movement = PatrolMovementConfig(type="patrol", waypoints=waypoints, mode="pingpong")

    drawing = AnimatedSpriteDrawingModel(
        id="old_man",
        type="animated_sprite",
        image="assets/sprites/old_man/old_man_sheet.png",
        scale=1.5,
        speed=50.0,
        anchor_offset_y=10,
        movement=movement,
    )

    # Hotspot defined relative to "old_man"
    # Relative polygon: a small square around (0,0) offset
    hotspot = HotspotModel(
        id="old_man_hotspot",
        target_entity_id="old_man",
        polygon=PixelPolygon(
            vertices=[
                PixelPoint(x=-10, y=-10),
                PixelPoint(x=10, y=-10),
                PixelPoint(x=10, y=10),
                PixelPoint(x=-10, y=10),
            ]
        ),
        walk_to=PixelPoint(x=-20, y=0),
        actions={"look": "Der alte Mann."},
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[hotspot],
    )

    # 2. Instantiate SceneManager
    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    # Instantiate the active MovingEntity and register it
    character = MovingEntity(
        position=Point(x=390.0, y=80.0),
        speed=50.0,
        scale=1.5,
        anchor_offset_y=10,
        movement_controller=PatrolMovementController(
            patrol_path=[wp.to_point() for wp in waypoints], patrol_mode="pingpong"
        ),
    )
    sm.register_entity(entity_id="old_man", entity=character)

    # 3. Test Initial State (Character at 390, 80)
    # Check click inside relative hotspot (at entity position 390, 80)
    hit_hs = sm.get_hotspot_at(position=Point(x=390, y=80))
    assert hit_hs is not None
    assert hit_hs.id == "old_man_hotspot"

    # Check resolved walk_to coordinates
    resolved_walk = sm.get_resolved_walk_to(hotspot=hotspot)
    assert resolved_walk is not None
    assert resolved_walk.x == 370  # 390 - 20
    assert resolved_walk.y == 80  # 80 + 0

    # Check click outside relative hotspot
    assert sm.get_hotspot_at(position=Point(x=100, y=100)) is None

    # 4. Move entity to a new position
    character.set_position(position=Point(x=300.0, y=80.0))

    # Click at the OLD absolute position (390, 80) should now miss
    assert sm.get_hotspot_at(position=Point(x=390, y=80)) is None

    # Click at the NEW absolute position (300, 80) should now hit
    new_hit_hs = sm.get_hotspot_at(position=Point(x=300, y=80))
    assert new_hit_hs is not None
    assert new_hit_hs.id == "old_man_hotspot"

    # Check updated resolved walk_to coordinates
    resolved_walk = sm.get_resolved_walk_to(hotspot=hotspot)
    assert resolved_walk is not None
    assert resolved_walk.x == 280  # 300 - 20
    assert resolved_walk.y == 80


def test_dynamic_hotspot_default_bounding_box():
    # Setup a mock SceneModel with hotspot having no polygon
    waypoints = [PixelPoint(x=100, y=100)]
    movement = PatrolMovementConfig(type="patrol", waypoints=waypoints, mode="pingpong")
    drawing = AnimatedSpriteDrawingModel(
        id="character_id",
        type="animated_sprite",
        image="assets/sprites/old_man/old_man_sheet.png",
        scale=1.5,
        speed=50.0,
        anchor_offset_y=10,
        movement=movement,
    )

    # Hotspot has NO polygon defined
    hotspot = HotspotModel(
        id="talk_hotspot",
        target_entity_id="character_id",
        polygon=None,
        walk_to=PixelPoint(x=-20, y=0),
        actions={"talk": "Hallo!"},
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[hotspot],
    )

    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    character = MovingEntity(
        position=Point(x=100.0, y=100.0),
        speed=50.0,
        scale=1.5,
        anchor_offset_y=10,
        radius=16.0,  # default radius
        movement_controller=PatrolMovementController(
            patrol_path=[wp.to_point() for wp in waypoints], patrol_mode="pingpong"
        ),
    )
    sm.register_entity(entity_id="character_id", entity=character)

    # Character is at (100, 100), scale=1.5, radius=16.0, anchor_offset_y=10, elevation=0.
    # Radius scaled: 16.0 * 1.5 = 24.0 -> min_x=-24, max_x=24 -> Absolute X: [76, 124]
    # Height scaled: 24.0 * 4 = 96.0 -> min_y=0, max_y=96 -> Absolute Y: [100, 196]

    # Click at (100, 120) should hit (X: 100 is in [76, 124], Y: 120 is in [100, 196])
    talk_hs = sm.get_hotspot_at(position=Point(x=100, y=120))
    assert talk_hs is not None
    assert talk_hs.id == "talk_hotspot"

    # Click outside bbox: X=130 (outside [76, 124])
    assert sm.get_hotspot_at(position=Point(x=130, y=120)) is None

    # Click outside bbox: Y=80 (outside [100, 196])
    assert sm.get_hotspot_at(position=Point(x=100, y=80)) is None


def test_embedded_hotspot_on_moving_drawing():
    """Verify that an embedded hotspot on an animated/moving drawing hit-tests dynamically."""
    from pacframework.core.interactions.models import EmbeddedHotspotModel

    waypoints = [PixelPoint(x=100, y=50), PixelPoint(x=200, y=50)]
    movement = PatrolMovementConfig(type="patrol", waypoints=waypoints, mode="pingpong")

    embedded_hs = EmbeddedHotspotModel(
        name="Old Man",
        walk_to=PixelPoint(x=-20, y=0),
        actions={"talk": "cutscene:talk_to_old_man", "look": "Der alte Mann."},
    )

    drawing = AnimatedSpriteDrawingModel(
        id="old_man",
        type="animated_sprite",
        image="assets/sprites/old_man/old_man_sheet.png",
        scale=1.5,
        speed=50.0,
        anchor_offset_y=10,
        movement=movement,
        hotspot=embedded_hs,
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=50, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[],  # Empty standalone hotspots list
    )

    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    character = MovingEntity(
        position=Point(x=150.0, y=50.0),
        speed=50.0,
        scale=1.5,
        anchor_offset_y=10,
        radius=16.0,
        movement_controller=PatrolMovementController(
            patrol_path=[wp.to_point() for wp in waypoints], patrol_mode="pingpong"
        ),
    )
    sm.register_entity(entity_id="old_man", entity=character)

    # Click on character should hit the embedded hotspot
    hit = sm.get_hotspot_at(position=Point(x=150, y=70))
    assert hit is not None
    assert hit.id == "old_man"
    assert hit.name == "Old Man"
    assert hit.actions["talk"] == "cutscene:talk_to_old_man"

    # Click outside should return None
    assert sm.get_hotspot_at(position=Point(x=300, y=70)) is None


def test_embedded_hotspot_on_static_drawing():
    """Verify that an embedded hotspot on a static drawing hit-tests against its drawbox."""
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.core.scene.drawings import DrawingBaseModel

    drawing = DrawingBaseModel(
        id="lantern",
        drawbox=PixelBoundingBox(
            bottom_left=PixelPoint(x=250, y=65),
            top_right=PixelPoint(x=270, y=213),
        ),
        hotspot=EmbeddedHotspotModel(
            name="Lantern",
            actions={"look": "A bright lantern."},
        ),
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=50, y=50),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[],
    )

    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    # Click inside lantern drawbox [250..270, 65..213]
    hit = sm.get_hotspot_at(position=Point(x=260, y=100))
    assert hit is not None
    assert hit.id == "lantern"
    assert hit.name == "Lantern"
    assert hit.actions["look"] == "A bright lantern."

    # Click outside lantern drawbox
    assert sm.get_hotspot_at(position=Point(x=280, y=100)) is None
