"""Unit tests for 'pac preview' CLI command."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from paccli.commands.preview import preview_cmd


def test_preview_cmd_missing_scene_and_state(tmp_path: Path) -> None:
    """Test preview command raises error if neither scene nor state-file provided."""
    runner = CliRunner()
    result = runner.invoke(preview_cmd, ["--project", str(tmp_path)])
    assert result.exit_code != 0
    assert "Must specify either --scene, --scene-file, or provide a --state-file" in result.output


@patch("pacframework.presentation.preview_bootstrap.launch_preview_window")
def test_preview_cmd_with_scene_file(mock_launch: MagicMock, tmp_path: Path) -> None:
    """Test preview command with explicit scene file."""
    from pacdesigner.state.scene_io import SceneIO

    scene = SceneIO.create_empty_scene(scene_id="staged_room")
    scene_file = tmp_path / "staged_room.staged.yaml"
    SceneIO.save_scene(scene=scene, target_path=scene_file)

    runner = CliRunner()
    result = runner.invoke(
        preview_cmd,
        ["--project", str(tmp_path), "--scene-file", str(scene_file)],
    )
    assert result.exit_code == 0
    mock_launch.assert_called_once()
    kwargs = mock_launch.call_args.kwargs
    assert kwargs["scene_id"] == "staged_room"
    assert kwargs["scene_file"] == scene_file


@patch("pacframework.presentation.preview_bootstrap.launch_preview_window")
@pytest.mark.feature("F-FW-CLI-003", hash="75e77")
@pytest.mark.constraint("F-FW-CLI-003-C-001", hash="00f7d")
@pytest.mark.constraint("F-FW-CLI-003-C-003", hash="c1e70")
def test_preview_cmd_with_scene(mock_launch: MagicMock, tmp_path: Path) -> None:
    """Test preview command with explicit scene."""
    runner = CliRunner()
    result = runner.invoke(preview_cmd, ["--project", str(tmp_path), "--scene", "scene_test"])
    assert result.exit_code == 0
    mock_launch.assert_called_once()
    kwargs = mock_launch.call_args.kwargs
    assert kwargs["scene_id"] == "scene_test"
    assert kwargs["isolate_scene"] is True
    assert kwargs["disable_menu"] is True


@patch("pacframework.presentation.preview_bootstrap.launch_preview_window")
@pytest.mark.constraint("F-FW-CLI-003-C-002", hash="513da")
def test_preview_cmd_with_state_file(mock_launch: MagicMock, tmp_path: Path) -> None:
    """Test preview command reading scene from state file."""
    state_file = tmp_path / "preview_state.json"
    state_data = {
        "metadata": {
            "slot_id": "slot_test",
            "scene_id": "scene_from_file",
            "scene_title": "Test",
            "timestamp": "2026-10-08T12:00:00Z",
            "playtime_seconds": 0.0,
        },
        "scene_id": "scene_from_file",
        "player_position": [120.0, 150.0],
        "player_facing": "up",
        "inventory": ["coin"],
        "ink_state": "{}",
        "custom_data": {},
    }
    state_file.write_text(json.dumps(state_data), encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(preview_cmd, ["--project", str(tmp_path), "--state-file", str(state_file)])
    assert result.exit_code == 0
    mock_launch.assert_called_once()
    kwargs = mock_launch.call_args.kwargs
    assert kwargs["scene_id"] == "scene_from_file"
    assert kwargs["state_payload"].inventory == ["coin"]
