"""Unit tests for CLI editor commands and scene subcommand execution."""

from pathlib import Path

from click.testing import CliRunner
from tests.functional.support.fixtures.editor_fixtures import MockedEditorWindowHarness

import pacframework.cli.commands.editor as editor_cmd_module
from pacframework.cli.main import cli


def test_cli_editor_help(cli_runner: CliRunner) -> None:
    """Verifies that 'pac editor --help' lists available editor commands."""
    assert editor_cmd_module is not None
    result = cli_runner.invoke(cli, ["editor", "--help"])
    assert result.exit_code == 0
    assert "scene" in result.output


def test_cli_editor_scene_invocation(
    cli_runner: CliRunner,
    mocked_editor_window_harness: MockedEditorWindowHarness,
) -> None:
    """Verifies invoking 'pac editor scene' launches the arcade window."""
    result = cli_runner.invoke(cli, ["editor", "scene"])
    assert result.exit_code == 0
    assert "Creating empty default scene" in result.output
    mocked_editor_window_harness.mock_window.assert_called_once()
    mocked_editor_window_harness.mock_view_class.assert_called_once()
    mocked_editor_window_harness.mock_window_instance.show_view.assert_called_once()
    mocked_editor_window_harness.mock_run.assert_called_once()


def test_cli_editor_scene_with_new_path(
    cli_runner: CliRunner,
    mocked_editor_window_harness: MockedEditorWindowHarness,
    tmp_path: Path,
) -> None:
    """Verifies invoking 'pac editor scene --path' with a new path."""
    target = tmp_path / "custom_room.scene.yaml"
    result = cli_runner.invoke(cli, ["editor", "scene", "--path", str(target)])
    assert result.exit_code == 0
    assert "Creating new scene 'custom_room'" in result.output
    mocked_editor_window_harness.mock_run.assert_called_once()


def test_cli_editor_scene_with_existing_file(
    cli_runner: CliRunner,
    mocked_editor_window_harness: MockedEditorWindowHarness,
    tmp_path: Path,
) -> None:
    """Verifies invoking 'pac editor scene --path' with an existing scene file."""
    from pacframework.editor.state.editor_context import EditorContext

    target = tmp_path / "existing.yaml"
    ctx = EditorContext.create_new(scene_id="existing", file_path=target)
    ctx.save()

    result = cli_runner.invoke(cli, ["editor", "scene", "--path", str(target)])
    assert result.exit_code == 0
    assert "Loading scene" in result.output
    mocked_editor_window_harness.mock_run.assert_called_once()


def test_cli_editor_scene_with_project(
    cli_runner: CliRunner,
    mocked_editor_window_harness: MockedEditorWindowHarness,
    tmp_path: Path,
) -> None:
    """Verifies invoking 'pac editor scene --project' with a project directory containing scenes."""
    from pacframework.editor.state.yaml_serializer import YAMLSerializer

    proj_dir = tmp_path / "game_proj"
    scenes_dir = proj_dir / "assets" / "data" / "scenes"
    scenes_dir.mkdir(parents=True)
    scene_model = YAMLSerializer.create_empty_scene(scene_id="proj_scene")
    scene_path = scenes_dir / "proj_scene.yaml"
    YAMLSerializer.save_scene(scene=scene_model, target_path=scene_path)

    result = cli_runner.invoke(cli, ["editor", "scene", "--project", str(proj_dir)])
    assert result.exit_code == 0
    assert "Opening project scene" in result.output
    mocked_editor_window_harness.mock_run.assert_called_once()
