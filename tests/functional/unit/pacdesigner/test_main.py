"""Unit tests for pacdesigner CLI entry point and project resolution."""

from pathlib import Path
from unittest.mock import patch

import pytest

from pacdesigner.main import main


@pytest.mark.spec("F-DSN-PROJECT-IO-001-C-001")
def test_pacdesigner_main_resolves_explicit_project_arg(qapp: object, tmp_path: Path) -> None:
    """Verify --project CLI argument resolves the target project directory."""
    proj_dir = tmp_path / "my_game"
    proj_dir.mkdir()
    with (
        patch("sys.argv", ["pacdesigner", "--project", str(proj_dir)]),
        patch.object(qapp, "exec", return_value=0),
        patch("pacdesigner.main.MainWindow") as mock_win,
        patch("sys.exit"),
    ):
        main()
        mock_win.assert_called_once()
        ctx = mock_win.call_args.kwargs["context"]
        assert ctx.project_root == proj_dir
