"""Unit tests for the pac lpc-creator CLI command."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner

from pacframework.cli.main import cli


class TestLpcCreatorCli:
    """Tests for pac lpc-creator command."""

    def test_missing_assets_dir_reports_error(self, tmp_path: Path) -> None:
        """Command fails with actionable error when assets directory does not exist."""
        runner = CliRunner()
        missing = tmp_path / "missing_lpc"
        result = runner.invoke(cli, ["lpc-creator", "--assets-dir", str(missing)])
        assert result.exit_code != 0
        assert "LPC assets directory not found" in result.output

    def test_launches_dialog_when_assets_dir_exists(self, tmp_path: Path) -> None:
        """Command invokes pacdesigner.sprite_creator module when assets exist."""
        runner = CliRunner()
        with patch("pacframework.cli.commands.lpc_creator.subprocess.run") as mock_run:
            result = runner.invoke(cli, ["lpc-creator", "--assets-dir", str(tmp_path)])

        assert result.exit_code == 0
        mock_run.assert_called_once()
