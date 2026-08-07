from pacframework.core.json.models import (
    HotspotModel,
    PatrollingCharacterDrawingModel,
    PatrolPathModel,
    PlayerSceneModel,
    SceneModel,
    SceneryModel,
)
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import SceneryCharacter
from pacframework.core.scene.scene_manager import SceneManager


def test_dynamic_hotspot_movement():
    # 1. Setup a mock SceneModel
    waypoints = [Point(x=390, y=80), Point(x=230, y=80)]
    patrol = PatrolPathModel(waypoints=waypoints, mode="pingpong")

    drawing = PatrollingCharacterDrawingModel(
        id="old_man",
        type="patrolling_character",
        image="assets/sprites/old_man/old_man_sheet.png",
        scale=1.5,
        speed=50.0,
        ground_offset=-10,
        patrol=patrol,
    )

    # Hotspot defined relative to "old_man"
    # Relative polygon: a small square around (0,0) offset
    hotspot = HotspotModel(
        id="old_man_hotspot",
        target_entity_id="old_man",
        polygon=Polygon(vertices=[Point(x=-10, y=-10), Point(x=10, y=-10), Point(x=10, y=10), Point(x=-10, y=10)]),
        walk_to=Point(x=-20, y=0),
        actions={"look": "Der alte Mann."},
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=Point(x=100, y=50),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=500, y=0), Point(x=500, y=200), Point(x=0, y=200)]),
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[hotspot],
    )

    # 2. Instantiate SceneManager
    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    # Instantiate the active SceneryCharacter and register it
    character = SceneryCharacter(
        x=390.0,
        y=80.0,
        patrol_path=waypoints,
        patrol_mode="pingpong",
        speed=50.0,
        scale=1.5,
        ground_offset=-10,
    )
    sm.register_entity("old_man", character)

    # 3. Test Initial State (Character at 390, 80)
    # Check click inside relative hotspot (at entity position 390, 80)
    assert sm.get_hotspot_at(390, 80) is not None
    assert sm.get_hotspot_at(390, 80).id == "old_man_hotspot"

    # Check resolved walk_to coordinates
    resolved_walk = sm.get_resolved_walk_to(hotspot)
    assert resolved_walk.x == 370  # 390 - 20
    assert resolved_walk.y == 80  # 80 + 0

    # Check click outside relative hotspot
    assert sm.get_hotspot_at(100, 100) is None

    # 4. Move entity to a new position
    character.set_position(300.0, 80.0)

    # Click at the OLD absolute position (390, 80) should now miss
    assert sm.get_hotspot_at(390, 80) is None

    # Click at the NEW absolute position (300, 80) should now hit
    assert sm.get_hotspot_at(300, 80) is not None
    assert sm.get_hotspot_at(300, 80).id == "old_man_hotspot"

    # Check updated resolved walk_to coordinates
    resolved_walk = sm.get_resolved_walk_to(hotspot)
    assert resolved_walk.x == 280  # 300 - 20
    assert resolved_walk.y == 80


def test_dynamic_hotspot_default_bounding_box():
    # Setup a mock SceneModel with hotspot having no polygon
    waypoints = [Point(x=100, y=100)]
    patrol = PatrolPathModel(waypoints=waypoints, mode="pingpong")
    drawing = PatrollingCharacterDrawingModel(
        id="character_id",
        type="patrolling_character",
        image="assets/sprites/old_man/old_man_sheet.png",
        scale=1.5,
        speed=50.0,
        ground_offset=-10,
        patrol=patrol,
    )

    # Hotspot has NO polygon defined
    hotspot = HotspotModel(
        id="talk_hotspot",
        target_entity_id="character_id",
        polygon=None,
        walk_to=Point(x=-20, y=0),
        actions={"talk": "Hallo!"},
    )

    scene_model = SceneModel(
        id="test_scene",
        player=PlayerSceneModel(
            start_point=Point(x=100, y=50),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=500, y=0), Point(x=500, y=200), Point(x=0, y=200)]),
            initial_action="wait",
        ),
        scenery=SceneryModel(background_image="assets/backgrounds/test.png", drawings=[drawing]),
        hotspots=[hotspot],
    )

    sm = SceneManager(scenes_path="assets/data/scenes", assets_path="assets")
    sm.current_scene = scene_model

    character = SceneryCharacter(
        x=100.0,
        y=100.0,
        patrol_path=waypoints,
        patrol_mode="pingpong",
        speed=50.0,
        scale=1.5,
        ground_offset=-10,
        radius=16.0,  # default radius
    )
    sm.register_entity("character_id", character)

    # Character is at (100, 100).
    # Default relative bounding box is:
    # X: [-radius, radius] -> [-16, 16] -> Absolute: [84, 116]
    # Y: [0, radius * 4] -> [0, 64] -> Absolute: [100, 164]

    # Click at (100, 120) should hit (X: 100 is in [84, 116], Y: 120 is in [100, 164])
    assert sm.get_hotspot_at(100, 120) is not None
    assert sm.get_hotspot_at(100, 120).id == "talk_hotspot"

    # Click outside default bbox: X=120 (outside [-16, 16])
    assert sm.get_hotspot_at(120, 120) is None

    # Click outside default bbox: Y=80 (outside [0, 64] relative)
    assert sm.get_hotspot_at(100, 80) is None
