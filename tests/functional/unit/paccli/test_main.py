"""Unit tests for PACFramework CLI entry point and root command group."""

import pytest
from click.testing import CliRunner

import paccli.main as cli_main
import pacframework
from paccli.main import cli, main


def test_cli_version() -> None:
    """Test that pac --version prints framework version."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])

    assert result.exit_code == 0
    assert f"pacframework, version {pacframework.__version__}" in result.output


@pytest.mark.parametrize("help_flag", ["-h", "--help"])
@pytest.mark.feature("F-FW-CLI-001", hash="0db1e")
@pytest.mark.constraint("F-FW-CLI-001-C-001", hash="67ba9")
@pytest.mark.constraint("F-FW-CLI-001-C-002", hash="e2834")
def test_cli_help(help_flag: str) -> None:
    """Test that pac -h and pac --help list description and available subcommands."""
    runner = CliRunner()
    result = runner.invoke(cli, [help_flag])

    assert result.exit_code == 0
    assert "PACFramework CLI:" in result.output
    assert "info" in result.output
    assert "schema" in result.output
    assert "lpc" in result.output
    assert "docs" in result.output
    assert "-h, --help" in result.output


def test_cli_main_wrapper(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that main() entry function invokes cli()."""
    called = False

    def fake_cli() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr(cli_main, "cli", fake_cli)
    main()
    assert called is True
