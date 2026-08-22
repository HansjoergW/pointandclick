from pacframework.core.json.models import (
    HotspotModel,
    PlayerSceneModel,
    Point,
    Polygon,
    SceneModel,
    SceneryModel,
)


def test_scene_model_instantiation():
    scene = SceneModel(
        id="test_room",
        player=PlayerSceneModel(
            start_point=Point(x=10, y=20),
            walkbox=Polygon(vertices=[Point(x=0, y=0), Point(x=100, y=100)]),
        ),
        scenery=SceneryModel(background_image="assets/bg.png"),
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
