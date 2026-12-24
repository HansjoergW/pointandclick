"""Unit tests for the pac lpc-creator CLI command."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from paccli.main import cli


class TestLpcCreatorCli:
    """Tests for pac lpc-creator command."""

    @pytest.mark.feature("F-FW-LPC-CLI-002", hash="0f2ea")
    @pytest.mark.constraint("F-FW-LPC-CLI-002-C-002", hash="82c7e")
    def test_missing_assets_dir_reports_error(self, tmp_path: Path) -> None:
        """Command fails with actionable error when assets directory does not exist."""
        runner = CliRunner()
        missing = tmp_path / "missing_lpc"
        result = runner.invoke(cli, ["lpc-creator", "--assets-dir", str(missing)])
        assert result.exit_code != 0
        assert "LPC assets directory not found" in result.output
        assert "pac lpc setup" in result.output

    def test_launches_dialog_when_assets_dir_exists(self, tmp_path: Path) -> None:
        """Command instantiates and executes LpcSpriteCreatorDialog in-process when assets exist."""
        runner = CliRunner()
        with (
            patch("paccli.commands.lpc_creator.QApplication") as mock_qapp,
            patch("paccli.commands.lpc_creator.LpcSpriteCreatorDialog") as mock_dialog_cls,
        ):
            mock_qapp.instance.return_value = mock_qapp
            result = runner.invoke(cli, ["lpc-creator", "--assets-dir", str(tmp_path)])

        assert result.exit_code == 0
        mock_dialog_cls.assert_called_once_with(
            assets_dir=tmp_path,
            definition_path=None,
            default_dir=None,
        )
        mock_dialog_cls.return_value.exec.assert_called_once()
