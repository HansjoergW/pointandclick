"""Unit tests for DrawingVisualSection flip controls and signal hygiene."""

from pathlib import Path

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.scene.models import PlayerSceneModel, SceneModel, SceneryModel, WalkboxModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


def _build_scene_context(tmp_path: Path) -> DocumentContext:
    """Create a DocumentContext with static, moving, and animated drawings."""
    static_d = StaticImageDrawingModel(
        id="crate",
        type="static_img_object",
        image="assets/objects/crate.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=20), top_right=PixelPoint(x=50, y=60)),
    )
    moving_d = MovingImageDrawingModel(
        id="cloud",
        type="moving_image",
        image="assets/objects/cloud.png",
        movement=PatrolMovementConfig(waypoints=[PixelPoint(x=0, y=0), PixelPoint(x=100, y=0)]),
    )
    anim_d = AnimatedSpriteDrawingModel(
        id="npc",
        type="animated_sprite",
        image="assets/sprites/npc.yaml",
        movement=PatrolMovementConfig(waypoints=[PixelPoint(x=10, y=10)]),
    )
    scene = SceneModel(
        id="room_flip_test",
        player=PlayerSceneModel(
            start_point=PixelPoint(x=100, y=100),
            walkboxes=[
                WalkboxModel(
                    id="walkbox_1",
                    polygon=PixelPolygon(
                        vertices=[
                            PixelPoint(x=0, y=0),
                            PixelPoint(x=400, y=0),
                            PixelPoint(x=400, y=200),
                            PixelPoint(x=0, y=200),
                        ]
                    ),
                )
            ],
        ),
        scenery=SceneryModel(drawings=[static_d, moving_d, anim_d]),
        hotspots=[],
    )
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)
    return ctx


@pytest.mark.spec("F-DSN-INSPECTOR-004-C-010")
def test_flip_controls_visibility_and_undo_redo_on_static_and_moving(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify Flip Horizontal/Vertical visibility, atomic QUndoCommand dispatch, and signal blocking."""
    ctx = _build_scene_context(tmp_path)

    # 1. Static image drawing: flip controls visible and undoable
    static_inspector = DrawingInspector(context=ctx, drawing_id="crate")
    qtbot.addWidget(static_inspector)
    static_inspector.show()

    assert not static_inspector._visual_section._flip_row_widget.isHidden()
    assert not static_inspector._flip_x_chk.isChecked()
    assert not static_inspector._flip_y_chk.isChecked()
    assert ctx.undo_stack.count() == 0

    changed_ids: list[str] = []
    ctx.drawing_changed.connect(changed_ids.append)

    static_inspector._flip_x_chk.setChecked(True)
    crate = ctx.get_drawing(drawing_id="crate")
    assert isinstance(crate, StaticImageDrawingModel)
    assert crate.is_flipped_x is True
    assert crate.is_flipped_y is False
    assert ctx.undo_stack.count() == 1
    assert "crate" in changed_ids

    static_inspector._flip_y_chk.setChecked(True)
    assert crate.is_flipped_x is True
    assert crate.is_flipped_y is True
    assert ctx.undo_stack.count() == 2

    # Undo restores previous flip state without re-emitting new undo commands on refresh
    ctx.undo_stack.undo()
    static_inspector.refresh()
    assert crate.is_flipped_y is False
    assert static_inspector._flip_y_chk.isChecked() is False
    ctx.undo_stack.undo()
    static_inspector.refresh()
    assert crate.is_flipped_x is False
    assert static_inspector._flip_x_chk.isChecked() is False
    assert ctx.undo_stack.count() == 2

    ctx.undo_stack.redo()
    static_inspector.refresh()
    assert crate.is_flipped_x is True
    assert static_inspector._flip_x_chk.isChecked() is True
    assert ctx.undo_stack.count() == 2

    # 2. Moving image drawing: flip controls visible
    moving_inspector = DrawingInspector(context=ctx, drawing_id="cloud")
    qtbot.addWidget(moving_inspector)
    moving_inspector.show()
    assert not moving_inspector._visual_section._flip_row_widget.isHidden()
    moving_inspector._flip_x_chk.setChecked(True)
    cloud = ctx.get_drawing(drawing_id="cloud")
    assert isinstance(cloud, MovingImageDrawingModel)
    assert cloud.is_flipped_x is True

    # 3. Animated sprite drawing: flip controls hidden
    anim_inspector = DrawingInspector(context=ctx, drawing_id="npc")
    qtbot.addWidget(anim_inspector)
    anim_inspector.show()
    assert anim_inspector._visual_section._flip_row_widget.isHidden()


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-011", hash="3e1d5")
def test_draw_shadow_checkbox_defaults_false_and_commits_undo_redo(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify DrawingVisualSection Render drop shadow defaults False and commits atomic QUndoCommand."""
    ctx = _build_scene_context(tmp_path)

    # 1. Animated sprite drawing: unchecked by default, atomic toggle + undo/redo
    anim_inspector = DrawingInspector(context=ctx, drawing_id="npc")
    qtbot.addWidget(anim_inspector)
    anim_inspector.show()

    assert not anim_inspector._visual_section._draw_shadow_chk.isHidden()
    assert anim_inspector._visual_section._draw_shadow_chk.isChecked() is False
    assert ctx.undo_stack.count() == 0

    anim_inspector._visual_section._draw_shadow_chk.setChecked(True)
    npc = ctx.get_drawing(drawing_id="npc")
    assert isinstance(npc, AnimatedSpriteDrawingModel)
    assert npc.draw_shadow is True
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    anim_inspector.refresh()
    assert npc.draw_shadow is False
    assert anim_inspector._visual_section._draw_shadow_chk.isChecked() is False

    ctx.undo_stack.redo()
    anim_inspector.refresh()
    assert npc.draw_shadow is True
    assert anim_inspector._visual_section._draw_shadow_chk.isChecked() is True

    # 2. Moving image drawing: unchecked by default and undoable
    moving_inspector = DrawingInspector(context=ctx, drawing_id="cloud")
    qtbot.addWidget(moving_inspector)
    moving_inspector.show()
    assert moving_inspector._visual_section._draw_shadow_chk.isChecked() is False
    moving_inspector._visual_section._draw_shadow_chk.setChecked(True)
    cloud = ctx.get_drawing(drawing_id="cloud")
    assert isinstance(cloud, MovingImageDrawingModel)
    assert cloud.draw_shadow is True

    # 3. Direct refresh with draw_shadow=None defaults unchecked (False)
    moving_inspector._visual_section.refresh(
        image_text="objects/crate.png",
        is_static=False,
        drawbox=None,
        ground_offset=0,
        draw_shadow=None,
    )
    assert moving_inspector._visual_section._draw_shadow_chk.isChecked() is False
