"""Unit tests for EntranceDetailInspector."""

from unittest.mock import MagicMock

import pytest

from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


def test_entrance_detail_inspector_initialization_and_field_changes(qapp: object) -> None:
    """Verify EntranceDetailInspector populates fields and dispatches SetEntranceCommand."""
    entrance = EntranceModel(
        position=PixelPoint(x=120, y=240),
        direction="right",
        initial_action="walk",
    )
    mock_context = MagicMock()
    mock_scene = MagicMock()
    mock_scene.player.entrances = {"door_entrance": entrance}
    mock_context.scene = mock_scene

    inspector = EntranceDetailInspector(
        context=mock_context,
        entrance_name="door_entrance",
    )

    assert inspector._x_spin.value() == 120
    assert inspector._y_spin.value() == 240
    assert inspector._direction_combo.currentText() == "right"
    assert inspector._initial_action_edit.text() == "walk"

    # Test coordinate modification
    inspector._x_spin.setValue(150)
    inspector._x_spin.editingFinished.emit()
    assert mock_context.push_command.called

    # Test direction change
    mock_context.push_command.reset_mock()
    inspector._direction_combo.setCurrentText("up")
    assert mock_context.push_command.called

    # Test initial action editing
    mock_context.push_command.reset_mock()
    inspector._initial_action_edit.setText("run")
    inspector._on_property_changed()
    assert mock_context.push_command.called


@pytest.mark.spec("F-DSN-CANVAS-008-C-006")
def test_entrance_detail_inspector_refresh_updates_fields_without_command(qapp: object) -> None:
    """Verify refresh() and signal connections update X/Y fields without pushing a command."""
    entrance = EntranceModel(position=PixelPoint(x=100, y=200), direction="right")
    mock_context = MagicMock()
    mock_scene = MagicMock()
    mock_scene.player.entrances = {"door_entrance": entrance}
    mock_context.scene = mock_scene

    inspector = EntranceDetailInspector(
        context=mock_context,
        entrance_name="door_entrance",
    )

    mock_context.environment_changed.connect.assert_called_once_with(inspector._load_data)
    mock_context.entrances_changed.connect.assert_called_once_with(inspector._load_data)

    mock_scene.player.entrances["door_entrance"] = EntranceModel(
        position=PixelPoint(x=310, y=420),
        direction="left",
    )
    mock_context.push_command.reset_mock()

    inspector.refresh()

    assert inspector._x_spin.value() == 310
    assert inspector._y_spin.value() == 420
    assert inspector._direction_combo.currentText() == "left"
    assert not mock_context.push_command.called


def test_entrance_detail_inspector_spinboxes_defer_commit_to_editing_finished(qapp: object) -> None:
    """Reproduce TASK-320: entrance X/Y spinboxes disable keyboardTracking and commit on editingFinished."""
    entrance = EntranceModel(position=PixelPoint(x=100, y=200), direction="right")
    mock_context = MagicMock()
    mock_scene = MagicMock()
    mock_scene.player.entrances = {"door_entrance": entrance}
    mock_context.scene = mock_scene

    inspector = EntranceDetailInspector(context=mock_context, entrance_name="door_entrance")

    assert inspector._x_spin.keyboardTracking() is False
    assert inspector._y_spin.keyboardTracking() is False

    inspector._x_spin.setValue(180)
    assert not mock_context.push_command.called
    inspector._x_spin.editingFinished.emit()
    assert mock_context.push_command.called


def test_entrance_detail_inspector_live_preview_and_atomic_undo(qapp: object) -> None:
    """Verify EntranceDetailInspector emits live preview on valueChanged and restores origin on undo."""
    from pacdesigner.state.document_context import DocumentContext

    ctx = DocumentContext()
    ctx.scene.player.entrances = {
        "door_entrance": EntranceModel(position=PixelPoint(x=100, y=200), direction="right"),
    }
    inspector = EntranceDetailInspector(context=ctx, entrance_name="door_entrance")
    env_events: list[bool] = []
    ctx.environment_changed.connect(lambda: env_events.append(True))

    inspector._x_spin.setValue(220)
    assert ctx.scene.player.entrances["door_entrance"].position == PixelPoint(x=220, y=200)
    assert len(env_events) >= 1
    assert ctx.undo_stack.count() == 0

    inspector._x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert ctx.scene.player.entrances["door_entrance"].position == PixelPoint(x=100, y=200)
    ctx.undo_stack.redo()
    assert ctx.scene.player.entrances["door_entrance"].position == PixelPoint(x=220, y=200)
