"""Tests for drawable and player character projection functions."""

from pathlib import Path

import pytest
from PySide6.QtGui import QColor, QImage, QPolygonF

from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.projection.drawable_projection import (
    create_drawable_element,
    create_player_element,
)
from pacdesigner.canvaspane.registries import reset_canvas_projector_registries
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel
from pacframework.rendering.animation.models import AnimationConfigModel, FrameSizeModel, SpriteManifestModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.fixture(autouse=True)
def _ensure_canvas_projectors_registered() -> None:
    """Guarantee default canvas drawing/movement projectors are registered in isolated workers."""
    reset_canvas_projector_registries()


def test_create_drawable_element_static_image(qapp: object, tmp_path: Path) -> None:
    """Verifies static image projection with drawbox."""
    img_path = tmp_path / "obj.png"
    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(QColor(100, 100, 100))
    img.save(str(img_path))

    drawing_model = StaticImageDrawingModel(
        id="chair_1",
        image="obj.png",
        drawbox=PixelBoundingBox(
            bottom_left=PixelPoint(x=10, y=20),
            top_right=PixelPoint(x=40, y=60),
        ),
        anchor_offset_y=0,
    )
    scene = SceneModel(
        id="test_scene",
        scenery=SceneryModel(drawings=[drawing_model]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=0, y=0),
            walkboxes=[WalkboxModel(id="main", polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0)]))],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    elem = create_drawable_element(
        context=context,
        drawing_id="chair_1",
        model=drawing_model,
        layer_visible=True,
        scene_height=720.0,
    )
    assert elem is not None
    assert isinstance(elem, DrawableElement)
    assert elem.ground_y == 700.0
    assert elem.scene_ground_y == 20.0


def test_create_drawable_element_animated_patrol_spawn(qapp: object, tmp_path: Path) -> None:
    """Verifies animated sprite with patrol movement spawn calculation."""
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
    scene = SceneModel(
        id="patrol_scene",
        scenery=SceneryModel(drawings=[anim_drawing]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=0, y=0),
            walkboxes=[WalkboxModel(id="main", polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0)]))],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    elem = create_drawable_element(
        context=context,
        drawing_id="patrol_1",
        model=anim_drawing,
        layer_visible=True,
        scene_height=720.0,
    )
    assert elem is not None
    assert elem.pivot.x() == 150.0
    assert elem.ground_y == 620.0
    assert elem.scene_ground_y == 100.0
    assert elem.movement is not None


@pytest.mark.spec("F-DSN-CANVAS-005-C-002", "F-DSN-CANVAS-009-C-010")
def test_create_drawable_element_ellipse_and_obstacle(qapp: object, tmp_path: Path) -> None:
    """Verifies animated sprite with ellipse movement and blocking obstacle."""
    sheet = QImage(32, 32, QImage.Format.Format_ARGB32)
    sheet.fill(QColor(0, 0, 255))
    sheet.save(str(tmp_path / "sheet.png"))

    manifest = SpriteManifestModel(
        sprite_id="bat_npc",
        image="sheet.png",
        frame_size=FrameSizeModel(width=32, height=32),
        animations={"idle": AnimationConfigModel(frames=[0], fps=1.0)},
    )
    manifest_path = tmp_path / "bat_npc.json"
    manifest_path.write_text(manifest.model_dump_json(), encoding="utf-8")

    bat_drawing = AnimatedSpriteDrawingModel(
        id="bat_1",
        image="bat_npc.json",
        scale=0.7,
        movement={
            "type": "ellipse",
            "center": [260.0, 65.0],
            "radius_x": 70.0,
            "radius_y": 10.0,
            "render_y_offset": 110.0,
        },
        blocks_movement=True,
        obstacle_depth_y=6,
        obstacle_width=20,
        draw_shadow=False,
    )
    scene = SceneModel(
        id="bat_scene",
        scenery=SceneryModel(drawings=[bat_drawing]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=0, y=0),
            walkboxes=[WalkboxModel(id="main", polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0)]))],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    elem = create_drawable_element(
        context=context,
        drawing_id="bat_1",
        model=bat_drawing,
        layer_visible=True,
        scene_height=720.0,
    )
    assert elem is not None
    assert elem.movement is not None
    assert elem.blocks_movement is True
    assert elem._obstacle_polygon is not None
    assert isinstance(elem._obstacle_polygon, QPolygonF)


def test_create_player_element(qapp: object, tmp_path: Path) -> None:
    """Verifies player preview character creation and perspective scaling."""
    player_config = PlayerSceneModel(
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
        id="player_scene",
        scenery=SceneryModel(drawings=[]),
        player=player_config,
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    player_elem = create_player_element(
        context=context,
        scene_height=720.0,
    )
    assert player_elem is not None
    assert isinstance(player_elem, PlayerCharacterElement)
    assert player_elem.scene_ground_y == 50.0
    assert player_elem.ground_y == 670.0
    assert player_elem.effective_scale == 1.5


def test_create_player_element_without_perspective_defaults_to_canonical_base_scale(
    qapp: object, tmp_path: Path
) -> None:
    """Verifies player character element defaults to canonical base_scale=1.5 when perspective scaling is None."""
    player_config = PlayerSceneModel(
        start_point=PixelPoint(x=320, y=90),
        walkboxes=[
            WalkboxModel(
                id="main",
                polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]),
            )
        ],
        perspective_scaling=None,
    )
    scene = SceneModel(
        id="room_inside",
        scenery=SceneryModel(drawings=[]),
        player=player_config,
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)

    player_elem = create_player_element(
        context=context,
        scene_height=360.0,
    )
    assert player_elem is not None
    assert player_elem._base_scale == 1.5
    assert player_elem.effective_scale == 1.5


@pytest.mark.constraint("F-DSN-CANVAS-009-C-015", hash="7fdfc")
def test_create_drawable_element_attaches_audio_emitter_and_visibility(qapp: object, tmp_path: Path) -> None:
    """Verify create_drawable_element binds AudioEmitterModel and respects <id>:audio guide visibility."""
    from pacdesigner.canvaspane.projection_builder import SceneProjectionBuilder
    from pacdesigner.canvaspane.scene_model import CanvasSceneModel
    from pacframework.core.audio.models import AudioBus, AudioEmitterModel
    from pacframework.core.scene.models import SceneAudioConfig

    img_path = tmp_path / "fountain.png"
    img_path.write_bytes(b"")
    model = StaticImageDrawingModel(
        id="fountain",
        image="fountain.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=100, y=50), top_right=PixelPoint(x=160, y=150)),
    )
    emitter = AudioEmitterModel(
        id="fountain_audio",
        file="water.wav",
        bus=AudioBus.AMBIENCE,
        target_entity_id="fountain",
        min_distance=90,
        max_distance=400,
    )
    scene = SceneModel(
        id="audio_scene",
        scenery=SceneryModel(drawings=[model]),
        audio=SceneAudioConfig(emitters=[emitter]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=100),
            walkboxes=[
                WalkboxModel(
                    id="main",
                    polygon=PixelPolygon(
                        vertices=[PixelPoint(x=0, y=0), PixelPoint(x=10, y=0), PixelPoint(x=10, y=10)]
                    ),
                )
            ],
        ),
        hotspots=[],
    )
    context = DocumentContext(scene=scene)
    context.set_project_root(project_root=tmp_path)
    context.set_item_visibility(entity_id="fountain:audio", pane="guide", visible=False)

    elem = create_drawable_element(
        context=context,
        drawing_id="fountain",
        model=model,
        layer_visible=True,
        scene_height=720.0,
    )
    assert elem is not None
    assert elem.audio_emitter == emitter
    assert elem.is_audio_guide_visible is False

    # Verify SceneProjectionBuilder routes <drawing_id>:audio guide visibility toggle dynamically
    scene_model = CanvasSceneModel()
    _builder = SceneProjectionBuilder(context=context, scene_model=scene_model)
    projected = scene_model.get_element(entity_id="fountain")
    assert projected is not None
    context.set_item_visibility(entity_id="fountain:audio", pane="guide", visible=True)
    assert elem.is_audio_guide_visible is False  # standalone element unaffected
    from pacdesigner.canvaspane.elements.drawable_element import DrawableElement

    assert isinstance(projected, DrawableElement)
    assert projected.is_audio_guide_visible is True
    context.set_item_visibility(entity_id="fountain:audio", pane="guide", visible=False)
    assert projected.is_audio_guide_visible is False


def test_create_player_element_propagates_draw_shadow(qapp: object, tmp_path: Path) -> None:
    """Verify create_player_element propagates player.draw_shadow rather than hardcoding True."""
    wb = WalkboxModel(
        id="main",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)]),
    )
    default_scene = SceneModel(
        id="room_default",
        scenery=SceneryModel(drawings=[]),
        player=PlayerSceneModel(start_point=PixelPoint(x=50, y=50), walkboxes=[wb]),
        hotspots=[],
    )
    default_ctx = DocumentContext(scene=default_scene)
    default_ctx.set_project_root(project_root=tmp_path)
    default_elem = create_player_element(context=default_ctx, scene_height=360.0)
    assert default_elem is not None
    assert default_elem._drawing._draw_shadow is False

    shadow_scene = SceneModel(
        id="room_shadow",
        scenery=SceneryModel(drawings=[]),
        player=PlayerSceneModel(start_point=PixelPoint(x=50, y=50), walkboxes=[wb], draw_shadow=True),
        hotspots=[],
    )
    shadow_ctx = DocumentContext(scene=shadow_scene)
    shadow_ctx.set_project_root(project_root=tmp_path)
    shadow_elem = create_player_element(context=shadow_ctx, scene_height=360.0)
    assert shadow_elem is not None
    assert shadow_elem._drawing._draw_shadow is True


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_create_player_element_inherits_manifest_defaults_and_applies_scene_overrides(
    qapp: object, tmp_path: Path
) -> None:
    """create_player_element resolves Player manifest defaults and respects explicit scene overrides."""
    player_dir = tmp_path / "assets" / "shared" / "sprites" / "player"
    player_dir.mkdir(parents=True)
    (player_dir / "player.yaml").write_text(
        "sprite_id: player\n"
        "image: player.png\n"
        "frame_size:\n  width: 64\n  height: 64\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 12\n  elevation: 25\n",
        encoding="utf-8",
        newline="\n",
    )

    wb = WalkboxModel(
        id="main",
        polygon=PixelPolygon(vertices=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0), PixelPoint(x=100, y=100)]),
    )
    inherited_scene = SceneModel(
        id="room_inherited",
        scenery=SceneryModel(drawings=[]),
        player=PlayerSceneModel(start_point=PixelPoint(x=50, y=50), walkboxes=[wb]),
        hotspots=[],
    )
    ctx_inherited = DocumentContext(scene=inherited_scene)
    ctx_inherited.set_project_root(project_root=tmp_path)
    elem_inherited = create_player_element(context=ctx_inherited, scene_height=360.0)
    assert elem_inherited is not None
    assert elem_inherited._drawing._draw_shadow is True
    assert elem_inherited._drawing.anchor_offset_y == 12.0
    assert elem_inherited._drawing.elevation == 25.0

    override_scene = SceneModel(
        id="room_override",
        scenery=SceneryModel(drawings=[]),
        player=PlayerSceneModel(
            start_point=PixelPoint(x=50, y=50),
            walkboxes=[wb],
            draw_shadow=False,
            anchor_offset_y=0,
            elevation=0,
        ),
        hotspots=[],
    )
    ctx_override = DocumentContext(scene=override_scene)
    ctx_override.set_project_root(project_root=tmp_path)
    elem_override = create_player_element(context=ctx_override, scene_height=360.0)
    assert elem_override is not None
    assert elem_override._drawing._draw_shadow is False
    assert elem_override._drawing.anchor_offset_y == 0.0
    assert elem_override._drawing.elevation == 0.0
