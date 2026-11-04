"""Unit tests for EntranceDetailInspector."""

from unittest.mock import MagicMock

from pacdesigner.inspector.player.entrance_detail_inspector import EntranceDetailInspector
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point


def test_entrance_detail_inspector_initialization_and_field_changes(qapp: object) -> None:
    """Verify EntranceDetailInspector populates fields and dispatches SetEntranceCommand."""
    entrance = EntranceModel(
        position=Point(x=120.0, y=240.0),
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

    assert inspector._x_spin.value() == 120.0
    assert inspector._y_spin.value() == 240.0
    assert inspector._direction_combo.currentText() == "right"
    assert inspector._initial_action_edit.text() == "walk"

    # Test coordinate modification
    inspector._x_spin.setValue(150.0)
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
