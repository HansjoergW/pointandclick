"""Unit tests for 'pac info' command."""

import platform
import sys

import arcade
import pytest
from click.testing import CliRunner

import pacframework
from paccli.commands.info import info_cmd
from paccli.main import cli


@pytest.mark.constraint("F-FW-CLI-001-C-003", hash="12bf2")
def test_cli_info_command() -> None:
    """Test that 'pac info' prints framework, runtime, system, and arcade details."""
    assert info_cmd.name == "info"
    runner = CliRunner()
    result = runner.invoke(cli, ["info"])

    assert result.exit_code == 0
    assert f"PACFramework: {pacframework.__version__}" in result.output
    assert f"Python:       {sys.version.split()[0]}" in result.output
    assert platform.platform() in result.output
    assert f"Arcade:       {arcade.__version__}" in result.output
