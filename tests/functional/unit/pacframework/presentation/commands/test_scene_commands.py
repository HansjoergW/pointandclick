"""Unit tests for presentation scene navigation commands."""

from unittest.mock import MagicMock

from pacframework.core.navigation.geometry import Point
from pacframework.presentation.commands.base import CommandContext
from pacframework.presentation.commands.scene_commands import ChangeSceneCommand


def test_change_scene_command_delegates_to_coordinator() -> None:
    mock_coord = MagicMock()
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, scene_coordinator=mock_coord)

    cmd = ChangeSceneCommand(target_scene="street", player_pos=Point(x=10.0, y=20.0))
    cmd.execute(context=ctx)

    mock_coord.change_scene.assert_called_once_with(
        target_scene="street",
        player_pos=Point(x=10.0, y=20.0),
    )


def test_change_scene_command_fallback_to_view() -> None:
    mock_view = MagicMock()
    ctx = CommandContext(view=mock_view, scene_coordinator=None)

    cmd = ChangeSceneCommand(target_scene="street", player_pos=Point(x=10.0, y=20.0))
    cmd.execute(context=ctx)

    mock_view.change_scene.assert_called_once_with(
        target_scene="street",
        player_pos=Point(x=10.0, y=20.0),
    )
