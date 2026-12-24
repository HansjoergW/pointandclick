"""Unit tests for the pac lpc setup Click command group."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from paccli.commands.lpc_setup import (
    DEFAULT_LPC_ASSETS_DIR,
    LpcSetupResult,
    LpcVerificationReport,
)
from paccli.main import cli


def _make_setup_result(*, assets_dir: Path, include_examples: bool = True) -> LpcSetupResult:
    """Create a synthetic LpcSetupResult for CLI output verification."""
    examples = (
        (assets_dir / "examples" / "example_detective" / "example_detective_sheet.png",) if include_examples else ()
    )
    return LpcSetupResult(
        assets_dir=assets_dir,
        imported_pngs=21318,
        copied_license_files=("CREDITS.csv", "LICENSE", "cc-by-sa-3_0.txt", "gpl-3_0.txt"),
        verification=LpcVerificationReport(
            assets_dir=assets_dir,
            category_count=23,
            png_count=21318,
            credits_rows=697,
            missing_items=(),
        ),
        generated_examples=examples,
    )


class TestLpcCli:
    """Tests for pac lpc setup CLI command options, output, and error handling."""

    @pytest.mark.feature("F-FW-LPC-CLI-001", hash="71adc")
    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-004", hash="ac486")
    def test_lpc_setup_defaults_and_output(self) -> None:
        """Invoking pac lpc setup with no options uses DEFAULT_LPC_ASSETS_DIR and prints summary."""
        runner = CliRunner()
        expected = _make_setup_result(assets_dir=DEFAULT_LPC_ASSETS_DIR, include_examples=True)
        with patch("paccli.commands.lpc.setup_lpc_assets", return_value=expected) as mock_setup:
            result = runner.invoke(cli, ["lpc", "setup"])

        assert result.exit_code == 0
        mock_setup.assert_called_once_with(
            assets_dir=DEFAULT_LPC_ASSETS_DIR,
            force=False,
            skip_examples=False,
        )
        assert "Imported 21318 PNG spritesheets across 23 categories." in result.output
        assert "697 attribution rows" in result.output
        assert "Generated 1 example spritesheet(s):" in result.output
        assert "LPC asset setup completed successfully." in result.output

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-004", hash="ac486")
    def test_lpc_setup_forwards_custom_flags(self, tmp_path: Path) -> None:
        """Custom --assets-dir, --force, and --skip-examples flags are forwarded cleanly."""
        runner = CliRunner()
        custom_dir = tmp_path / "custom_lpc"
        expected = _make_setup_result(assets_dir=custom_dir, include_examples=False)
        with patch("paccli.commands.lpc.setup_lpc_assets", return_value=expected) as mock_setup:
            result = runner.invoke(
                cli,
                ["lpc", "setup", "--assets-dir", str(custom_dir), "--force", "--skip-examples"],
            )

        assert result.exit_code == 0
        mock_setup.assert_called_once_with(
            assets_dir=custom_dir,
            force=True,
            skip_examples=True,
        )
        assert "Generated" not in result.output

    @pytest.mark.constraint("F-FW-LPC-CLI-001-C-004", hash="ac486")
    def test_lpc_setup_translates_runtime_error_to_click_exception(self, tmp_path: Path) -> None:
        """RuntimeError from setup service surfaces as non-zero exit with clean error message."""
        runner = CliRunner()
        with patch(
            "paccli.commands.lpc.setup_lpc_assets",
            side_effect=RuntimeError("Target LPC assets directory is not empty"),
        ):
            result = runner.invoke(cli, ["lpc", "setup", "--assets-dir", str(tmp_path)])

        assert result.exit_code != 0
        assert "Target LPC assets directory is not empty" in result.output
