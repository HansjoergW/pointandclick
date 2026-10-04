"""Unit tests for CLI editor commands."""

from typing import Any
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

import pacframework.cli.commands.editor as editor_cmd_module
from pacframework.cli.main import cli


def test_cli_editor_help() -> None:
    """Verifies that 'pac editor --help' lists available editor commands."""
    assert editor_cmd_module is not None
    runner = CliRunner()
    result = runner.invoke(cli, ["editor", "--help"])
    assert result.exit_code == 0
    assert "scene" in result.output


def test_cli_editor_scene_invocation() -> None:
    """Verifies invoking 'pac editor scene' launches the arcade window."""
    runner = CliRunner()
    with (
        patch("arcade.Window") as mock_window,
        patch("pacframework.editor.views.scene_editor_view.SceneEditorView") as mock_view_cls,
        patch("arcade.run") as mock_run,
    ):
        mock_win_instance = MagicMock()
        mock_window.return_value = mock_win_instance

        result = runner.invoke(cli, ["editor", "scene"])
        assert result.exit_code == 0
        assert "Creating empty default scene" in result.output
        mock_window.assert_called_once()
        mock_view_cls.assert_called_once()
        mock_win_instance.show_view.assert_called_once()
        mock_run.assert_called_once()


def test_cli_editor_scene_with_new_path(tmp_path: Any) -> None:
    """Verifies invoking 'pac editor scene --path' with a new path."""
    runner = CliRunner()
    target = tmp_path / "custom_room.scene.yaml"
    with (
        patch("arcade.Window") as mock_window,
        patch("pacframework.editor.views.scene_editor_view.SceneEditorView"),
        patch("arcade.run") as mock_run,
    ):
        mock_win_instance = MagicMock()
        mock_window.return_value = mock_win_instance

        result = runner.invoke(cli, ["editor", "scene", "--path", str(target)])
        assert result.exit_code == 0
        assert "Creating new scene 'custom_room'" in result.output
        mock_run.assert_called_once()


def test_cli_editor_scene_with_existing_file(tmp_path: Any) -> None:
    """Verifies invoking 'pac editor scene --path' with an existing scene file."""
    from pacframework.editor.state.editor_context import EditorContext

    target = tmp_path / "existing.yaml"
    ctx = EditorContext.create_new(scene_id="existing", file_path=target)
    ctx.save()

    runner = CliRunner()
    with (
        patch("arcade.Window") as mock_window,
        patch("pacframework.editor.views.scene_editor_view.SceneEditorView"),
        patch("arcade.run") as mock_run,
    ):
        mock_win_instance = MagicMock()
        mock_window.return_value = mock_win_instance

        result = runner.invoke(cli, ["editor", "scene", "--path", str(target)])
        assert result.exit_code == 0
        assert "Loading scene" in result.output
        mock_run.assert_called_once()


def test_cli_editor_scene_with_project(tmp_path: Any) -> None:
    """Verifies invoking 'pac editor scene --project' with a project directory containing scenes."""
    from pacframework.editor.state.yaml_serializer import YAMLSerializer

    proj_dir = tmp_path / "game_proj"
    scenes_dir = proj_dir / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True)
    scene_model = YAMLSerializer.create_empty_scene(scene_id="proj_scene")
    scene_path = scenes_dir / "proj_scene.yaml"
    YAMLSerializer.save_scene(scene=scene_model, target_path=scene_path)

    runner = CliRunner()
    with (
        patch("arcade.Window") as mock_window,
        patch("pacframework.editor.views.scene_editor_view.SceneEditorView"),
        patch("arcade.run") as mock_run,
    ):
        mock_win_instance = MagicMock()
        mock_window.return_value = mock_win_instance

        result = runner.invoke(cli, ["editor", "scene", "--project", str(proj_dir)])
        assert result.exit_code == 0
        assert "Opening project scene" in result.output
        mock_run.assert_called_once()
