import pytest
from pydantic import ValidationError

from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import (
    PlayerSceneModel,
    SceneModel,
    SceneryLayerModel,
    SceneryModel,
    WalkboxModel,
    WorldBoundsModel,
)


@pytest.mark.feature("F-FW-SCENE-RENDERING-001", hash="fe920")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-001", hash="a133a")
@pytest.mark.feature("F-FW-INTERACTION-INVENTORY-001", hash="b4356")
@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-001-C-001", hash="5f134")
def test_scene_model_instantiation():
    scene = SceneModel(
        id="test_room",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=10, y=20),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)]
                    ),
                )
            ],
        ),
        scenery=SceneryModel(
            background_image="assets/bg.png",
            world_bounds=WorldBoundsModel(width=3840, height=720),
        ),
        hotspots=[
            HotspotModel(
                id="door",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=10)]),
                actions={"look": "A door"},
            )
        ],
    )
    assert scene.id == "test_room"
    assert scene.player.start_point is not None
    assert scene.player.start_point.x == 10
    assert len(scene.hotspots) == 1
    assert scene.scenery.world_bounds is not None
    assert scene.scenery.world_bounds.width == 3840
    assert scene.scenery.world_bounds.height == 720


def test_world_bounds_model_standalone():
    wb = WorldBoundsModel(width=2560, height=1440)
    assert wb.width == 2560
    assert wb.height == 1440


def test_scene_audio_config_parsing():
    from pacframework.core.scene.models import SceneAudioConfig, SceneAudioTrackModel

    audio_dict = {
        "music": {
            "file": "audio/music/main.ogg",
            "volume": 0.9,
            "loop": True,
            "fade_in_sec": 1.5,
            "fade_out_sec": 1.0,
        },
        "ambience": "audio/ambience/rain.ogg",
    }
    scene_audio = SceneAudioConfig.model_validate(audio_dict)
    assert isinstance(scene_audio.music, SceneAudioTrackModel)
    assert scene_audio.music.file == "audio/music/main.ogg"
    assert scene_audio.music.volume == 0.9
    assert scene_audio.music.fade_in_sec == 1.5
    assert scene_audio.ambience == "audio/ambience/rain.ogg"


@pytest.mark.constraint("F-FW-SCENE-RENDERING-002-C-005", hash="a9412")
def test_scenery_layer_model_scale_defaults_and_validation() -> None:
    """SceneryLayerModel defaults scale_x/scale_y to 1.0 and rejects non-positive values."""
    default_layer = SceneryLayerModel(id="bg_default", image="backgrounds/sky.png")
    assert default_layer.scale_x == 1.0
    assert default_layer.scale_y == 1.0

    scaled_layer = SceneryLayerModel(
        id="bg_scaled",
        image="backgrounds/sky.png",
        scale_x=2.5,
        scale_y=0.5,
    )
    assert scaled_layer.scale_x == 2.5
    assert scaled_layer.scale_y == 0.5

    with pytest.raises(ValidationError):
        SceneryLayerModel(id="bad_x", image="backgrounds/sky.png", scale_x=0.0)
    with pytest.raises(ValidationError):
        SceneryLayerModel(id="bad_y", image="backgrounds/sky.png", scale_y=-1.0)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-006", hash="ec02c")
def test_player_scene_model_walkboxes_validation() -> None:
    """PlayerSceneModel enforces min_length=1, unique trimmed IDs, and optional enabled_if."""
    tri = PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=50, y=100)])

    wb1 = WalkboxModel(id="  main_street  ", polygon=tri, enabled_if="  bridge_open  ")
    wb2 = WalkboxModel(id="alcove", polygon=tri, enabled_if="   ")
    assert wb1.id == "main_street"
    assert wb1.enabled_if == "bridge_open"
    assert wb2.enabled_if is None

    player = PlayerSceneModel(walkboxes=[wb1, wb2])
    assert len(player.walkboxes) == 2

    with pytest.raises(ValidationError):
        WalkboxModel(id="   ", polygon=tri)

    with pytest.raises(ValidationError):
        PlayerSceneModel(walkboxes=[])

    with pytest.raises(ValidationError):
        PlayerSceneModel(
            walkboxes=[
                WalkboxModel(id="dup", polygon=tri),
                WalkboxModel(id="dup", polygon=tri),
            ]
        )


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-006", hash="76ca5")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_player_scene_model_draw_shadow_default_and_override() -> None:
    """PlayerSceneModel defaults visual overrides to None (inherit) and serializes explicit values."""
    tri = PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=50, y=100)])
    wb = WalkboxModel(id="main", polygon=tri)

    default_player = PlayerSceneModel(walkboxes=[wb])
    assert default_player.draw_shadow is None
    assert default_player.anchor_offset_y is None
    assert default_player.elevation is None
    dumped_default = default_player.model_dump(exclude_none=True)
    assert "draw_shadow" not in dumped_default
    assert "anchor_offset_y" not in dumped_default
    assert "elevation" not in dumped_default

    override_player = PlayerSceneModel(walkboxes=[wb], draw_shadow=False, anchor_offset_y=0, elevation=25)
    assert override_player.draw_shadow is False
    assert override_player.anchor_offset_y == 0
    assert override_player.elevation == 25
    dumped_override = override_player.model_dump(exclude_none=True)
    assert dumped_override["draw_shadow"] is False
    assert dumped_override["anchor_offset_y"] == 0
    assert dumped_override["elevation"] == 25
