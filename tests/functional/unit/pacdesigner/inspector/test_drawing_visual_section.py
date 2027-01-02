"""Unit tests for DrawingVisualSection flip controls and signal hygiene."""

from pathlib import Path

import pytest
from pytestqt.qtbot import QtBot

from pacdesigner.inspector.drawing_inspector import DrawingInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation import PixelBoundingBox, PixelPoint, PixelPolygon
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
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
    assert npc.draw_shadow is None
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
        anchor_offset_y=0,
        elevation=0,
        draw_shadow=None,
    )
    assert moving_inspector._visual_section._draw_shadow_chk.isChecked() is False


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-002", hash="fcbf6")
def test_anchor_offset_y_and_elevation_two_tier_undo_redo(qtbot: QtBot) -> None:
    """Verify DrawingVisualSection anchor_offset_y and elevation use two-tier preview + atomic undo/redo."""
    ctx = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="hero_npc",
        image="sprites/hero.yaml",
        anchor_offset_y=4,
        elevation=10,
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
    )
    ctx.scene.scenery.drawings = [drawing]
    inspector = DrawingInspector(context=ctx, drawing_id="hero_npc")
    qtbot.addWidget(inspector)
    inspector.show()

    vs = inspector._visual_section
    assert vs._anchor_offset_y_spin.value() == 4
    assert vs._elevation_spin.value() == 10
    assert ctx.undo_stack.count() == 0

    # Live preview via valueChanged does not push to undo stack
    vs._anchor_offset_y_spin.setValue(12)
    assert drawing.anchor_offset_y == 12
    assert ctx.undo_stack.count() == 0

    # Commit via editingFinished pushes single atomic command
    vs._anchor_offset_y_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert drawing.anchor_offset_y == 12

    ctx.undo_stack.undo()
    inspector.refresh()
    assert drawing.anchor_offset_y == 4
    assert vs._anchor_offset_y_spin.value() == 4

    # Elevation preview + atomic commit + undo/redo
    vs._elevation_spin.setValue(45)
    assert drawing.elevation == 45
    assert ctx.undo_stack.count() == 1
    vs._elevation_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1  # replaced undone branch
    assert drawing.elevation == 45

    ctx.undo_stack.undo()
    inspector.refresh()
    assert drawing.elevation == 10
    assert vs._elevation_spin.value() == 10

    ctx.undo_stack.redo()
    inspector.refresh()
    assert drawing.elevation == 45
    assert vs._elevation_spin.value() == 45


def _setup_npc_manifest_context(*, tmp_path: Path) -> tuple[DocumentContext, AnimatedSpriteDrawingModel]:
    """Create a scene context whose animated_sprite 'npc' references a manifest with non-default visuals."""
    npc_dir = tmp_path / "assets" / "shared" / "sprites" / "npc"
    npc_dir.mkdir(parents=True)
    (npc_dir / "npc.yaml").write_text(
        "sprite_id: npc\n"
        "image: npc.png\n"
        "frame_size:\n  width: 64\n  height: 64\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 8\n  elevation: 60\n",
        encoding="utf-8",
        newline="\n",
    )
    ctx = _build_scene_context(tmp_path)
    npc = ctx.get_drawing(drawing_id="npc")
    assert isinstance(npc, AnimatedSpriteDrawingModel)
    npc.image = "shared/sprites/npc/npc.yaml"
    return ctx, npc


@pytest.mark.constraint("F-DSN-INSPECTOR-004-C-012", hash="88d6f")
def test_drawing_visual_section_manifest_inherit_override_reset_and_yaml_save(qtbot: QtBot, tmp_path: Path) -> None:
    """DrawingVisualSection displays manifest defaults for animated_sprite, resets via undo, and omits None on save."""
    import yaml

    from pacdesigner.state.scene_io import SceneIO

    ctx, npc = _setup_npc_manifest_context(tmp_path=tmp_path)
    inspector = DrawingInspector(context=ctx, drawing_id="npc")
    qtbot.addWidget(inspector)
    inspector.show()
    vs = inspector._visual_section

    assert (vs._draw_shadow_chk.isChecked(), vs._anchor_offset_y_spin.value(), vs._elevation_spin.value()) == (
        True,
        8,
        60,
    )
    assert vs._draw_shadow_row.status_label.text() == "(Inherited)"
    assert vs._anchor_offset_y_row.status_label.text() == "(Inherited)"
    assert vs._elevation_row.status_label.text() == "(Inherited)"
    assert vs._draw_shadow_row.reset_button.isEnabled() is False

    # Override draw_shadow=False and elevation=0
    vs._draw_shadow_chk.setChecked(False)
    vs._elevation_spin.setValue(0)
    vs._elevation_spin.editingFinished.emit()
    inspector.refresh()
    assert (npc.draw_shadow, npc.elevation) == (False, 0)
    assert vs._draw_shadow_row.status_label.text() == "(Override)"
    assert vs._elevation_row.status_label.text() == "(Override)"

    out_yaml = tmp_path / "scene.yaml"
    SceneIO.save_scene(scene=ctx.scene, target_path=out_yaml)
    saved_npc = next(
        d for d in yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["scenery"]["drawings"] if d["id"] == "npc"
    )
    assert saved_npc["draw_shadow"] is False
    assert saved_npc["elevation"] == 0
    assert "anchor_offset_y" not in saved_npc

    # Reset back to inherited via Reset buttons
    vs._draw_shadow_row.reset_button.click()
    vs._elevation_row.reset_button.click()
    inspector.refresh()
    assert (npc.draw_shadow, npc.elevation) == (None, None)
    assert (vs._draw_shadow_chk.isChecked(), vs._elevation_spin.value()) == (True, 60)
    assert vs._draw_shadow_row.status_label.text() == "(Inherited)"
    assert vs._elevation_row.status_label.text() == "(Inherited)"

    SceneIO.save_scene(scene=ctx.scene, target_path=out_yaml)
    saved_after = next(
        d for d in yaml.safe_load(out_yaml.read_text(encoding="utf-8"))["scenery"]["drawings"] if d["id"] == "npc"
    )
    assert "draw_shadow" not in saved_after
    assert "elevation" not in saved_after

    ctx.undo_stack.undo()
    inspector.refresh()
    assert npc.elevation == 0
    assert vs._elevation_row.status_label.text() == "(Override)"


def test_drawbox_coordinates_live_preview_and_atomic_undo_redo(qtbot: QtBot, tmp_path: Path) -> None:
    """Reproduce TASK-343: Drawbox coordinate spinboxes must preview live and commit atomically via QUndoStack."""
    ctx = _build_scene_context(tmp_path)
    crate = ctx.get_drawing(drawing_id="crate")
    assert isinstance(crate, StaticImageDrawingModel)
    inspector = DrawingInspector(context=ctx, drawing_id="crate")
    qtbot.addWidget(inspector)
    inspector.show()

    vs = inspector._visual_section
    changed_ids: list[str] = []
    ctx.drawing_changed.connect(changed_ids.append)

    assert ctx.undo_stack.count() == 0
    # Live preview via valueChanged updates model + emits drawing_changed without pushing undo command
    vs._x1_spin.setValue(25)
    assert crate.drawbox is not None
    assert crate.drawbox.bottom_left.x == 25
    assert "crate" in changed_ids
    assert ctx.undo_stack.count() == 0

    # Commit via editingFinished pushes single atomic command
    vs._x1_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert crate.drawbox.bottom_left.x == 25

    ctx.undo_stack.undo()
    inspector.refresh()
    assert crate.drawbox.bottom_left.x == 10
    assert vs._x1_spin.value() == 10

    ctx.undo_stack.redo()
    inspector.refresh()
    assert crate.drawbox.bottom_left.x == 25
    assert vs._x1_spin.value() == 25


def test_scale_and_speed_live_preview_and_atomic_undo_redo(qtbot: QtBot, tmp_path: Path) -> None:
    """Reproduce TASK-343: Scale and Speed spinboxes must preview live and commit atomically via QUndoStack."""
    ctx = _build_scene_context(tmp_path)
    cloud = ctx.get_drawing(drawing_id="cloud")
    assert isinstance(cloud, MovingImageDrawingModel)
    inspector = DrawingInspector(context=ctx, drawing_id="cloud")
    qtbot.addWidget(inspector)
    inspector.show()

    vs = inspector._visual_section
    changed_ids: list[str] = []
    ctx.drawing_changed.connect(changed_ids.append)

    # Scale live preview + atomic commit + undo/redo
    vs._scale_spin.setValue(2.5)
    assert cloud.scale == 2.5
    assert "cloud" in changed_ids
    assert ctx.undo_stack.count() == 0

    vs._scale_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    inspector.refresh()
    assert cloud.scale == 1.0
    ctx.undo_stack.redo()
    inspector.refresh()
    assert cloud.scale == 2.5

    # Speed live preview + atomic commit + undo/redo
    changed_ids.clear()
    vs._speed_spin.setValue(180.0)
    assert cloud.speed == 180.0
    assert "cloud" in changed_ids
    assert ctx.undo_stack.count() == 1

    vs._speed_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 2
    ctx.undo_stack.undo()
    inspector.refresh()
    assert cloud.speed == 100.0
    ctx.undo_stack.redo()
    inspector.refresh()
    assert cloud.speed == 180.0


def test_drawbox_aspect_lock_and_none_origin_undo_redo(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify aspect-locked drawbox live preview and None-origin drawbox undo symmetry."""
    from unittest.mock import patch

    ctx = _build_scene_context(tmp_path)
    crate = ctx.get_drawing(drawing_id="crate")
    assert isinstance(crate, StaticImageDrawingModel)
    inspector = DrawingInspector(context=ctx, drawing_id="crate")
    qtbot.addWidget(inspector)
    inspector.show()

    vs = inspector._visual_section
    vs._aspect_lock_chk.setChecked(True)
    with patch.object(vs, "_get_native_aspect", return_value=2.0):
        vs._x2_spin.setValue(90)  # width = 80 -> locked height = 40 -> y2 = 20 + 40 = 60
        assert vs._y2_spin.value() == 60
        assert crate.drawbox is not None
        assert crate.drawbox.top_right == PixelPoint(x=90, y=60)
        assert ctx.undo_stack.count() == 0

        vs._x2_spin.editingFinished.emit()
        assert ctx.undo_stack.count() == 1
        ctx.undo_stack.undo()
        assert crate.drawbox.top_right == PixelPoint(x=50, y=60)

    # Drawbox starting as None restores None on undo
    crate.drawbox = None
    vs._aspect_lock_chk.setChecked(False)
    vs._x1_spin.setValue(5)
    assert crate.drawbox is not None
    vs._x1_spin.editingFinished.emit()
    ctx.undo_stack.undo()
    assert crate.drawbox is None


def test_sprite_browse_and_create_sprite_export_undo_redo(qtbot: QtBot, tmp_path: Path) -> None:
    """Verify animated sprite Browse Asset and Create Sprite export commit via QUndoStack."""
    from unittest.mock import MagicMock, patch

    ctx = _build_scene_context(tmp_path)
    npc = ctx.get_drawing(drawing_id="npc")
    assert isinstance(npc, AnimatedSpriteDrawingModel)
    inspector = DrawingInspector(context=ctx, drawing_id="npc")
    qtbot.addWidget(inspector)

    vs = inspector._visual_section
    mock_dlg = MagicMock()
    mock_dlg.exec.return_value = 1
    mock_dlg.get_selected_asset.return_value = "assets/sprites/npc_alt.yaml"
    with patch("pacdesigner.inspector.drawing_visual_section.SpriteSheetPicker") as mock_cls:
        mock_cls.DialogCode.Accepted = 1
        mock_cls.return_value = mock_dlg
        vs._on_browse_asset()

    assert npc.image == "assets/sprites/npc_alt.yaml"
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert npc.image == "assets/sprites/npc.yaml"

    exported_path = tmp_path / "assets" / "sprites" / "hero_new.yaml"
    vs._on_sprite_exported(manifest_path=exported_path)
    assert npc.image == "assets/sprites/hero_new.yaml"
    ctx.undo_stack.undo()
    assert npc.image == "assets/sprites/npc.yaml"
