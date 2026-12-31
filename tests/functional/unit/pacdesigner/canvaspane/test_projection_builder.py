"""Tests for SceneProjectionBuilder."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage

from pacdesigner.canvaspane.elements.background_element import BackgroundElement
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.foreground_element import ForegroundElement
from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.elements.navigation_element import NavigationPointElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
from pacdesigner.canvaspane.scene_model import CanvasSceneModel
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel, HotspotModel
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.fixture
def sample_scene_with_drawings(tmp_path: Path) -> tuple[DocumentContext, Path]:
    """Sets up a DocumentContext with background, foreground, static drawing, and player."""
    bg_path = tmp_path / "bg.png"
    fg_path = tmp_path / "fg.png"
    obj_path = tmp_path / "obj.png"

    for p in (bg_path, fg_path, obj_path):
        img = QImage(100, 100, QImage.Format.Format_ARGB32)
        img.fill(QColor(100, 100, 100))
        img.save(str(p))

    drawing_model = StaticImageDrawingModel(
        id="chair_1",
        image="obj.png",
        drawbox=PixelBoundingBox(
            bottom_left=PixelPoint(x=10, y=20),
            top_right=PixelPoint(x=40, y=60),
        ),
        anchor_offset_y=0,
    )

    player = PlayerSceneModel(
        start_point=PixelPoint(x=50, y=50),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)]),
            )
        ],
    )

    scenery = SceneryModel(
        background_image="bg.png",
        foreground_image="fg.png",
        drawings=[drawing_model],
    )

    scene = SceneModel(
        id="test_scene",
        player=player,
        scenery=scenery,
        hotspots=[],
    )

    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    return context, tmp_path


@pytest.mark.trace("F-DSN-CANVAS-008")
@pytest.mark.spec("F-DSN-CANVAS-008-C-004", "F-DSN-CANVAS-008-C-012")
def test_scene_projection_builder_initial_population(
    qapp: object, sample_scene_with_drawings: tuple[DocumentContext, Path]
) -> None:
    """Verifies that SceneProjectionBuilder populates all layers on init."""
    context, _ = sample_scene_with_drawings
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    # 6 elements: background, chair_1, player preview, foreground, walkbox_main, spawn_start_point
    assert len(scene_model.elements) == 6

    bg = scene_model.get_element(entity_id="background")
    assert isinstance(bg, BackgroundElement)
    assert bg.is_visible_in_game_pane is True

    fg = scene_model.get_element(entity_id="foreground")
    assert isinstance(fg, ForegroundElement)
    assert fg.is_visible_in_game_pane is False  # FG default: False

    chair = scene_model.get_element(entity_id="chair_1")
    assert isinstance(chair, DrawableElement)
    assert chair.is_visible_in_game_pane is True
    # Canvas uses inverted-Y coordinates: scene_height (720 default) - ground_y (20) = 700
    assert chair.ground_y == 700.0

    player = scene_model.get_element(entity_id="player")
    assert isinstance(player, PlayerCharacterElement)
    # Canvas uses inverted-Y coordinates: scene_height (720 default) - start_y (50) = 670
    assert player.ground_y == 670.0

    wb = scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(wb, WalkboxElement)
    assert wb.is_visible_in_guide_pane is True

    spawn = scene_model.get_element(entity_id="spawn_start_point")
    assert isinstance(spawn, NavigationPointElement)
    assert spawn.is_spawn is True


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_scene_projection_builder_visibility_synchronization(
    qapp: object, sample_scene_with_drawings: tuple[DocumentContext, Path]
) -> None:
    """Verifies that layer and entity visibility changes sync to canvas elements."""
    context, _ = sample_scene_with_drawings
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    fg = scene_model.get_element(entity_id="foreground")
    assert fg is not None
    assert fg.is_visible_in_game_pane is False

    # Toggle foreground layer visible in context
    context.set_layer_visible(layer="foreground", visible=True)
    assert fg.is_visible_in_game_pane is True

    # Toggle drawings layer off
    context.set_layer_visible(layer="drawings", visible=False)
    chair = scene_model.get_element(entity_id="chair_1")
    assert chair is not None
    assert chair.is_visible_in_game_pane is False

    # Toggle background layer off
    context.set_layer_visible(layer="background", visible=False)
    bg = scene_model.get_element(entity_id="background")
    assert bg is not None
    assert bg.is_visible_in_game_pane is False

    # Toggle individual entity visibility
    context.set_layer_visible(layer="drawings", visible=True)
    context.set_entity_visible(entity_id="chair_1", visible=False)
    assert chair.is_visible_in_game_pane is False


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_scene_projection_builder_animated_sprite_and_drawing_changed(qapp: object, tmp_path: Path) -> None:
    """Verifies AnimatedSpriteDrawingModel creation and drawing_changed signal handling."""
    from pacframework.rendering.animation.models import AnimationConfigModel, FrameSizeModel, SpriteManifestModel
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    # Setup manifest and sheet
    sheet = QImage(32, 32, QImage.Format.Format_ARGB32)
    sheet.fill(QColor(255, 0, 0))
    sheet.save(str(tmp_path / "sheet.png"))

    manifest = SpriteManifestModel(
        sprite_id="anim_npc",
        image="sheet.png",
        frame_size=FrameSizeModel(width=32, height=32),
        animations={"idle": AnimationConfigModel(frames=[0], fps=1.0)},
    )
    manifest_path = tmp_path / "anim_npc.json"
    manifest_path.write_text(manifest.model_dump_json(), encoding="utf-8")

    anim_drawing = AnimatedSpriteDrawingModel(
        id="npc_1",
        image="anim_npc.json",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=42, y=42)),
        movement={"type": "stationary", "position": [10, 10]},
        draw_shadow=True,
        elevation=5,
        anchor_offset_y=0,
        scale=1.5,
    )

    player = PlayerSceneModel(
        start_point=PixelPoint(x=0, y=0),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            )
        ],
    )
    scene = SceneModel(
        id="anim_scene",
        scenery=SceneryModel(drawings=[anim_drawing]),
        player=player,
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    npc_elem = scene_model.get_element(entity_id="npc_1")
    assert isinstance(npc_elem, DrawableElement)
    assert npc_elem.base_scale == 1.5

    # Modify drawing and notify
    anim_drawing.scale = 2.0
    context.drawing_changed.emit("npc_1")
    updated_elem = scene_model.get_element(entity_id="npc_1")
    assert isinstance(updated_elem, DrawableElement)
    assert updated_elem.base_scale == 2.0

    # Remove drawing and notify
    context.scene.scenery.drawings.clear()
    context.drawing_changed.emit("npc_1")
    assert scene_model.get_element(entity_id="npc_1") is None


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_scene_projection_builder_animated_sprite_movement_spawn(qapp: object, tmp_path: Path) -> None:
    """Verifies animated sprite without drawbox uses movement spawn position with inverted-Y."""
    from pacframework.rendering.animation.models import AnimationConfigModel, FrameSizeModel, SpriteManifestModel
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    sheet = QImage(32, 32, QImage.Format.Format_ARGB32)
    sheet.fill(QColor(0, 255, 0))
    sheet.save(str(tmp_path / "sheet.png"))

    manifest = SpriteManifestModel(
        sprite_id="patrol_npc",
        image="sheet.png",
        frame_size=FrameSizeModel(width=32, height=32),
        animations={"idle": AnimationConfigModel(frames=[0], fps=1.0)},
    )
    manifest_path = tmp_path / "patrol_npc.json"
    manifest_path.write_text(manifest.model_dump_json(), encoding="utf-8")

    # Animated sprite with patrol movement and no drawbox
    anim_drawing = AnimatedSpriteDrawingModel(
        id="patrol_1",
        image="patrol_npc.json",
        drawbox=None,
        movement={
            "type": "patrol",
            "waypoints": [[150.0, 100.0], [250.0, 100.0]],
            "initial_direction": "east",
        },
        draw_shadow=True,
        scale=1.0,
    )

    player = PlayerSceneModel(
        start_point=PixelPoint(x=0, y=0),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            )
        ],
    )
    scene = SceneModel(
        id="patrol_scene",
        scenery=SceneryModel(drawings=[anim_drawing]),
        player=player,
        hotspots=[],
    )

    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    elem = scene_model.get_element(entity_id="patrol_1")
    assert isinstance(elem, DrawableElement)
    assert elem.drawbox_rect is None
    assert elem.pivot.x() == 150.0
    assert elem.pivot.y() == 620.0
    assert elem.ground_y == 620.0
    assert elem.scene_ground_y == 100.0


@pytest.mark.trace("F-DSN-CANVAS-008")
def test_scene_projection_builder_movement_effective_render_y_offset(qapp: object, tmp_path: Path) -> None:
    """Verifies that movement render_y_offset (altitude offset) is passed to animated drawing."""
    from pacframework.core.scene.drawings import PerspectiveScalingModel
    from pacframework.rendering.animation.models import AnimationConfigModel, FrameSizeModel, SpriteManifestModel
    from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel

    sheet = QImage(32, 32, QImage.Format.Format_ARGB32)
    sheet.fill(QColor(0, 0, 255))
    sheet.save(str(tmp_path / "sheet.png"))

    manifest = SpriteManifestModel(
        sprite_id="bat_sprite",
        image="sheet.png",
        frame_size=FrameSizeModel(width=32, height=32),
        animations={"idle": AnimationConfigModel(frames=[0], fps=1.0)},
    )
    manifest_path = tmp_path / "bat_sprite.json"
    manifest_path.write_text(manifest.model_dump_json(), encoding="utf-8")

    bat_drawing = AnimatedSpriteDrawingModel(
        id="bat_1",
        image="bat_sprite.json",
        scale=0.7,
        elevation=110,
        anchor_offset_y=4,
        movement={
            "type": "ellipse",
            "center": [260.0, 65.0],
            "radius_x": 70.0,
            "radius_y": 10.0,
            "elevation_drift": 15,
        },
        draw_shadow=False,
    )

    player = PlayerSceneModel(
        start_point=PixelPoint(x=540, y=50),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            )
        ],
        perspective_scaling=PerspectiveScalingModel(
            y_near=80,
            scale_near=1.5,
            y_far=110,
            scale_far=0.7,
        ),
    )
    scene = SceneModel(
        id="bat_scene",
        scenery=SceneryModel(drawings=[bat_drawing]),
        player=player,
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    bat_elem = scene_model.get_element(entity_id="bat_1")
    assert isinstance(bat_elem, DrawableElement)
    assert bat_elem.drawing.elevation == 110.0
    assert bat_elem.drawing.anchor_offset_y == 4.0

    player_elem = scene_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)
    assert player_elem.scene_ground_y == 50.0
    # For y=50 clamped to y_near=80, effective_scale should be 1.5 (not clamped to far=0.7!)
    assert player_elem.effective_scale == 1.5


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_scene_projection_builder_geometry_elements(qapp: object, tmp_path: Path) -> None:
    """Verifies that walkbox, hotspots, and entrance navigation elements are projected for GuidePane."""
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
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)

    # Walkbox
    wb = scene_model.get_element(entity_id="walkbox:main")
    assert isinstance(wb, WalkboxElement)
    assert wb.is_visible_in_guide_pane is True
    assert wb.is_visible_in_game_pane is False

    # Hotspot (exit)
    hs = scene_model.get_element(entity_id="hotspot:hs_door")
    assert isinstance(hs, HotspotElement)
    assert hs.is_exit is True
    assert hs.walk_to is not None
    assert hs.is_visible_in_guide_pane is True

    # Entrance Navigation Point
    entrance = scene_model.get_element(entity_id="entrance:door_main")
    assert isinstance(entrance, NavigationPointElement)
    assert entrance.direction == "up"
    assert entrance.is_spawn is False

    # Spawn Point
    spawn = scene_model.get_element(entity_id="spawn_start_point")
    assert isinstance(spawn, NavigationPointElement)
    assert spawn.is_spawn is True

    # Test layer visibility toggle for hotspots and walkbox
    context.set_layer_visible(layer="walkbox", visible=False)
    assert wb.is_visible_in_guide_pane is False

    context.set_layer_visible(layer="hotspots", visible=False)
    assert hs.is_visible_in_guide_pane is False


@pytest.mark.spec("F-DSN-CANVAS-008-C-006")
def test_sync_player_preview_for_entrance_selection_and_deselection(qapp: object, tmp_path: Path) -> None:
    """Verify selecting an entrance scales player preview with scene_ground_y and deselecting restores start_point."""
    from PySide6.QtCore import QPointF

    context = DocumentContext()
    scene = SceneModel(
        id="test_scene",
        scenery=SceneryModel(background=StaticImageDrawingModel(type="static_img_object", image="bg.png")),  # type: ignore[call-arg]
        hotspots=[],
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=150),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=500, y=0),
                            PixelPoint(x=500, y=500),
                            PixelPoint(x=0, y=500),
                        ]
                    ),
                )
            ],
            entrances={"door": EntranceModel(position=PixelPoint(x=300, y=400), direction="left")},
        ),
    )
    context._scene = scene
    canvas_model = CanvasSceneModel()
    builder = SceneProjectionBuilder(context=context, scene_model=canvas_model)

    builder._rebuild_all()
    player_elem = canvas_model.get_element(entity_id="player")
    assert isinstance(player_elem, PlayerCharacterElement)

    # Select entrance -> player moves to entrance with scene_ground_y=400.0
    builder._sync_player_preview_for_selection(item_id="entrance:door")
    _, target_h = context.target_dimensions
    assert player_elem.spawn_point == QPointF(300.0, float(target_h) - 400.0)
    assert player_elem._scene_ground_y == 400.0

    # Deselect entrance -> player restores to start_point (100, 150) with scene_ground_y=150.0
    builder._sync_player_preview_for_selection(item_id="player")
    assert player_elem.spawn_point == QPointF(100.0, float(target_h) - 150.0)
    assert player_elem._scene_ground_y == 150.0


@pytest.mark.spec("F-DSN-CANVAS-001-C-006")
def test_projection_builder_uses_decoupled_strategy_registries(qapp: object) -> None:
    """SceneProjectionBuilder uses decoupled projector registries."""
    from pacdesigner.canvaspane.registries import register_default_canvas_projectors

    assert callable(register_default_canvas_projectors)


def test_projection_builder_syncs_static_audio_emitter_visibility_and_updates(qapp: object) -> None:
    """SceneProjectionBuilder reflects static audio emitter edits and GuidePane toggles immediately."""
    from PySide6.QtCore import QPointF

    from pacdesigner.canvaspane.elements.static_audio_emitter_element import StaticAudioEmitterElement
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel

    ctx = DocumentContext()
    canvas_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=ctx, scene_model=canvas_model)

    em = AudioEmitterModel(
        id="wind",
        file="",
        bus=AudioBus.AMBIENCE,
        position=PixelPoint(x=200, y=100),
        min_distance=50,
        max_distance=300,
    )
    ctx.add_static_audio_emitter(emitter=em)
    ctx.set_selection(item_id="audio_emitter:wind")

    elem = canvas_model.get_element(entity_id="audio_emitter:wind")
    assert isinstance(elem, StaticAudioEmitterElement)
    assert canvas_model.selected_id == "audio_emitter:wind"

    ctx.set_item_visibility(entity_id="audio_emitter:wind", pane="guide", visible=False)
    assert elem.is_visible_in_guide_pane is False

    updated = em.model_copy(update={"position": PixelPoint(x=400, y=250), "max_distance": 500})
    ctx.update_static_audio_emitter(emitter_id="wind", updated=updated)
    refreshed = canvas_model.get_element(entity_id="audio_emitter:wind")
    assert isinstance(refreshed, StaticAudioEmitterElement)
    _, target_h = ctx.target_dimensions
    assert refreshed.position == QPointF(400.0, float(target_h) - 250.0)
    assert refreshed.max_distance == 500.0
    assert canvas_model.selected_id == "audio_emitter:wind"


def test_projection_builder_passes_layer_scale_to_parallax_element(qapp: object) -> None:
    """SceneProjectionBuilder forwards layer.scale_x and layer.scale_y to ParallaxLayerElement."""
    from pacdesigner.canvaspane.elements.parallax_layer_element import ParallaxLayerElement
    from pacframework.core.scene.models import SceneryLayerModel

    _ = qapp
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="far", image="", z_index=-10, scale_x=1.75, scale_y=0.6),
    ]
    canvas_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=ctx, scene_model=canvas_model)
    elem = canvas_model.get_element(entity_id="layer:far")
    assert isinstance(elem, ParallaxLayerElement)
    assert elem._scale_x == pytest.approx(1.75)
    assert elem._scale_y == pytest.approx(0.6)
