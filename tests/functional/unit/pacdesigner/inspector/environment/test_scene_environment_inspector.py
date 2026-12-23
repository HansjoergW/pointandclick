"""Unit tests for SceneEnvironmentInspector (scene-level world_bounds editing)."""

from pathlib import Path

import pytest

from pacdesigner.inspector.environment.scene_environment_inspector import SceneEnvironmentInspector
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-004", hash="1b02c")
def test_scene_environment_inspector_defaults_and_toggle(qapp: object, tmp_path: Path) -> None:
    """When world_bounds is None, spinboxes are disabled with viewport_dimensions; toggling uses atomic undo."""
    _ = qapp
    config_dir = tmp_path / "assets" / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "game_config.yaml").write_text(
        "assets:\n  assets_dir: assets\n"
        "window:\n  width: 640\n  height: 360\n  title: Test\n"
        "resolution:\n  virtual_width: 640\n  virtual_height: 360\n"
        "gameplay:\n  starting_scene: room_test\n",
        encoding="utf-8",
    )

    ctx = DocumentContext()
    ctx.set_project_root(project_root=tmp_path)
    inspector = SceneEnvironmentInspector(context=ctx)

    # Default state: world_bounds is None -> unchecked, disabled, showing 640x360
    assert ctx.scene.scenery.world_bounds is None
    assert inspector._custom_bounds_chk.isChecked() is False
    assert inspector._wb_width_spin.isEnabled() is False
    assert inspector._wb_height_spin.isEnabled() is False
    assert inspector._wb_width_spin.value() == 640
    assert inspector._wb_height_spin.value() == 360

    # Check Use Custom World Bounds -> initializes to viewport_dimensions via atomic undo
    inspector._custom_bounds_chk.setChecked(True)
    assert ctx.scene.scenery.world_bounds is not None
    assert ctx.scene.scenery.world_bounds.width == 640
    assert ctx.scene.scenery.world_bounds.height == 360
    assert inspector._wb_width_spin.isEnabled() is True
    assert inspector._wb_height_spin.isEnabled() is True
    assert ctx.undo_stack.count() == 1

    # Undo restores None
    ctx.undo_stack.undo()
    inspector.refresh()
    assert ctx.scene.scenery.world_bounds is None
    assert inspector._custom_bounds_chk.isChecked() is False
    assert inspector._wb_width_spin.isEnabled() is False


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-004", hash="1b02c")
def test_scene_environment_inspector_fallback_1280x720_and_two_tier_commit(qapp: object) -> None:
    """Fallback viewport is 1280x720; spinboxes live-preview on valueChanged and commit once on editingFinished."""
    _ = qapp
    ctx = DocumentContext()
    inspector = SceneEnvironmentInspector(context=ctx)

    assert inspector._wb_width_spin.value() == 1280
    assert inspector._wb_height_spin.value() == 720

    # Enable custom bounds
    inspector._custom_bounds_chk.setChecked(True)
    assert ctx.undo_stack.count() == 1

    # Live preview via valueChanged updates model without pushing an undo command
    inspector._wb_width_spin.setValue(2560)
    assert ctx.scene.scenery.world_bounds is not None
    assert ctx.scene.scenery.world_bounds.width == 2560
    assert ctx.undo_stack.count() == 1

    # Commit via editingFinished pushes a single atomic undo command
    inspector._wb_width_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 2
    assert ctx.scene.scenery.world_bounds.width == 2560

    # Undo restores 1280
    ctx.undo_stack.undo()
    assert ctx.scene.scenery.world_bounds is not None
    assert ctx.scene.scenery.world_bounds.width == 1280

    # Redo restores 2560, then uncheck resets to None via atomic undo
    ctx.undo_stack.redo()
    inspector.refresh()
    inspector._custom_bounds_chk.setChecked(False)
    assert ctx.scene.scenery.world_bounds is None
    assert ctx.undo_stack.count() == 3

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.world_bounds is not None
    assert ctx.scene.scenery.world_bounds.width == 2560


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-006", hash="ae7e6")
def test_scene_environment_inspector_global_perspective_scaling(qapp: object) -> None:
    """SceneEnvironmentInspector edits scene.scenery.perspective_scaling with two-tier dispatch and undo."""
    _ = qapp
    ctx = DocumentContext()
    inspector = SceneEnvironmentInspector(context=ctx)

    assert ctx.scene.scenery.perspective_scaling is None
    assert inspector._perspective_group.isChecked() is False

    # Toggle ON initializes scene global perspective scaling via atomic undo
    inspector._perspective_group.setChecked(True)
    assert ctx.scene.scenery.perspective_scaling is not None
    assert ctx.scene.scenery.perspective_scaling.y_near == 100
    assert ctx.scene.scenery.perspective_scaling.y_far == 350
    assert ctx.undo_stack.count() == 1

    # Two-tier spinner dispatch: valueChanged live-previews without pushing undo
    inspector._y_near_spin.setValue(120)
    assert ctx.scene.scenery.perspective_scaling.y_near == 120
    assert ctx.undo_stack.count() == 1

    # editingFinished commits single atomic command
    inspector._y_near_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 2
    assert ctx.scene.scenery.perspective_scaling.y_near == 120

    # Undo restores 100
    ctx.undo_stack.undo()
    assert ctx.scene.scenery.perspective_scaling is not None
    assert ctx.scene.scenery.perspective_scaling.y_near == 100

    # Redo restores 120, toggle OFF resets to None
    ctx.undo_stack.redo()
    inspector.refresh()
    inspector._perspective_group.setChecked(False)
    assert ctx.scene.scenery.perspective_scaling is None
    assert ctx.undo_stack.count() == 3

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.perspective_scaling is not None
    assert ctx.scene.scenery.perspective_scaling.y_near == 120
