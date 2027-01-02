"""Tests for geometry projection functions."""

from pathlib import Path

from PySide6.QtCore import QPointF
from PySide6.QtGui import QImage

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.projection.geometry_projection import project_geometry_elements
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel, HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel


def test_project_geometry_elements(qapp: object, tmp_path: Path) -> None:
    """Verifies that walkbox, hotspots, entrance pins, and spawn points are projected."""
    player = PlayerSceneModel(
        start_point=PixelPoint(x=100, y=100),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=200, y=0), PixelPoint(x=200, y=100)]),
            )
        ],
        entrances={
            "door_main": EntranceModel(position=PixelPoint(x=150, y=80), direction="up"),
        },
    )
    door_hotspot = HotspotModel(
        id="hs_door",
        name="Exit Door",
        polygon=PixelPolygon(vertices=[PixelPoint(x=140, y=80), PixelPoint(x=160, y=80), PixelPoint(x=160, y=120)]),
        actions={"exit": "room_hallway"},
        walk_to=PixelPoint(x=150, y=85),
    )
    scene = SceneModel(
        id="geo_scene",
        scenery=SceneryModel(drawings=[]),
        player=player,
        hotspots=[door_hotspot],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    scene_model = CanvasSceneModel()

    project_geometry_elements(
        context=context,
        scene_model=scene_model,
        scene_height=720.0,
    )

    # 1. Walkbox
    wb = scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(wb, WalkboxElement)
    assert wb.is_visible_in_guide_pane is True
    assert wb.is_visible_in_game_pane is False

    # 2. Hotspot (exit)
    hs = scene_model.get_element(entity_id="hotspot:hs_door")
    assert isinstance(hs, HotspotElement)
    assert hs.is_exit is True
    assert hs.walk_to == QPointF(150.0, 720.0 - 85.0)

    # 3. Entrance navigation marker
    ent = scene_model.get_element(entity_id="entrance:door_main")
    assert isinstance(ent, NavigationPointElement)
    assert ent.direction == "up"
    assert ent.is_spawn is False

    # 4. Spawn point marker
    spawn = scene_model.get_element(entity_id="spawn_start_point")
    assert isinstance(spawn, NavigationPointElement)
    assert spawn.is_spawn is True
    assert spawn.position == QPointF(100.0, 720.0 - 100.0)


def test_project_geometry_elements_target_entity_hotspot(qapp: object, tmp_path: Path) -> None:
    """Verifies that hotspots with target_entity_id derive bounds from the target drawing."""
    from PySide6.QtCore import QRectF

    from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
    from pacdesigner.canvaspane.elements.drawable_element import DrawableElement

    scene_model = CanvasSceneModel()
    # Add target drawing element with known drawbox
    img_path = tmp_path / "target.png"
    img = QImage(32, 32, QImage.Format.Format_ARGB32)
    img.save(str(img_path))
    target_drawable = DrawableElement(
        element_id="target_npc",
        drawing=StaticDrawing(image_path=img_path),
        pivot=QPointF(120.0, 260.0),
        scene_ground_y=460.0,
        base_width=40,
        base_height=60,
        visible=True,
    )
    scene_model.add_element(element=target_drawable)

    entity_hotspot = HotspotModel(
        id="hs_npc",
        target_entity_id="target_npc",
        actions={"look": "Look at NPC"},
    )
    scene = SceneModel(
        id="target_geo_scene",
        scenery=SceneryModel(drawings=[]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=0, y=0),
            walkboxes=[WalkboxModel(id="main", polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0)]))],
        ),
        hotspots=[entity_hotspot],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    project_geometry_elements(
        context=context,
        scene_model=scene_model,
        scene_height=720.0,
    )

    hs = scene_model.get_element(entity_id="hotspot:hs_npc")
    assert isinstance(hs, HotspotElement)
    assert not hs.polygon.isEmpty()
    assert hs.polygon.boundingRect() == QRectF(100.0, 200.0, 40.0, 60.0)


def test_project_geometry_elements_embedded_drawing_hotspot(qapp: object, tmp_path: Path) -> None:
    """Verifies that embedded hotspots defined directly on Scenery drawings are projected into CanvasSceneModel."""
    from PySide6.QtCore import QRectF

    from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
    from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
    from pacframework.core.interactions.models import EmbeddedHotspotModel
    from pacframework.core.scene.drawings import DrawingBaseModel

    scene_model = CanvasSceneModel()
    img_path = tmp_path / "old_man.png"
    img = QImage(32, 32, QImage.Format.Format_ARGB32)
    img.save(str(img_path))
    target_drawable = DrawableElement(
        element_id="old_man",
        drawing=StaticDrawing(image_path=img_path),
        pivot=QPointF(225.0, 220.0),
        scene_ground_y=500.0,
        base_width=50,
        base_height=70,
        visible=True,
    )
    scene_model.add_element(element=target_drawable)

    drawing = DrawingBaseModel(
        id="old_man",
        width=50,
        height=70,
        hotspot=EmbeddedHotspotModel(
            name="Old Man",
            walk_to=PixelPoint(x=190, y=150),
            actions={"talk": "cutscene:talk_to_old_man"},
        ),
    )
    scene = SceneModel(
        id="embedded_geo_scene",
        scenery=SceneryModel(drawings=[drawing]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=0, y=0),
            walkboxes=[WalkboxModel(id="main", polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0)]))],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    project_geometry_elements(
        context=context,
        scene_model=scene_model,
        scene_height=720.0,
    )

    hs = scene_model.get_element(entity_id="hotspot:old_man")
    assert isinstance(hs, HotspotElement)
    assert hs.walk_to == QPointF(190.0, 720.0 - 150.0)
    assert not hs.polygon.isEmpty()
    assert hs.polygon.boundingRect() == QRectF(200.0, 150.0, 50.0, 70.0)


def test_project_geometry_elements_static_audio_emitters_and_none_position_guard(qapp: object) -> None:
    """Verify static audio emitters project to StaticAudioEmitterElement and skip position=None safely."""
    from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    scene_model = CanvasSceneModel()
    ctx = DocumentContext()
    ctx.scene.audio = SceneAudioConfig(
        emitters=[
            AudioEmitterModel(
                id="fountain_hum",
                file="",
                bus=AudioBus.AMBIENCE,
                position=PixelPoint(x=240, y=120),
                min_distance=75,
                max_distance=350,
            ),
            AudioEmitterModel(
                id="no_pos_emitter",
                file="",
                bus=AudioBus.AMBIENCE,
                position=None,
            ),
            AudioEmitterModel(
                id="bat_snd",
                file="",
                bus=AudioBus.SFX,
                target_entity_id="bat_1",
            ),
        ]
    )
    ctx.set_item_visibility(entity_id="audio_emitter:fountain_hum", pane="guide", visible=False)

    project_geometry_elements(context=ctx, scene_model=scene_model, scene_height=720.0)

    elem = scene_model.get_element(entity_id="audio_emitter:fountain_hum")
    assert isinstance(elem, StaticAudioEmitterElement)
    assert elem.position == QPointF(240.0, 720.0 - 120.0)
    assert elem.min_distance == 75.0
    assert elem.max_distance == 350.0
    assert elem.is_visible_in_guide_pane is False

    assert scene_model.get_element(entity_id="audio_emitter:no_pos_emitter") is None
    assert scene_model.get_element(entity_id="audio_emitter:bat_snd") is None
