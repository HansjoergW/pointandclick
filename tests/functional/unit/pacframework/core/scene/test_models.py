from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryModel,
    WorldBoundsModel,
)


def test_scene_model_instantiation():
    scene = SceneModel(
        id="test_room",
        player=PlayerSceneModel(
            start_point=Point(x=10, y=20),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=100)]),
        ),
        scenery=SceneryModel(
            background_image="assets/bg.png",
            world_bounds=WorldBoundsModel(width=3840, height=720),
        ),
        hotspots=[
            HotspotModel(
                id="door",
                polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=10, y=10)]),
                actions={"look": "A door"},
            )
        ],
    )
    assert scene.id == "test_room"
    assert scene.player.start_point.x == 10
    assert len(scene.hotspots) == 1
    assert scene.scenery.world_bounds is not None
    assert scene.scenery.world_bounds.width == 3840
    assert scene.scenery.world_bounds.height == 720


def test_world_bounds_model_standalone():
    wb = WorldBoundsModel(width=2560, height=1440)
    assert wb.width == 2560
    assert wb.height == 1440
