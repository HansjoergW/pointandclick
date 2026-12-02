"""CLI-User-perspective Page Object Driver facade wrapping click.testing.CliRunner."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import yaml
from click.testing import CliRunner, Result

from paccli.main import cli


class CliAppDriver:
    """User-intent driver facade for invoking ``pac`` CLI commands in an isolated sandbox."""

    def __init__(self, *, tmp_path: Path, slowmo_ms: int = 0) -> None:
        """Initialize the CLI driver backed by an isolated temporary directory.

        Args:
            tmp_path: Pytest temporary directory for sandboxed CLI artifacts.
            slowmo_ms: Optional pacing delay in milliseconds between announced steps.
        """
        self._tmp_path = tmp_path
        self._slowmo_ms = slowmo_ms
        self._runner = CliRunner()
        self._last_result: Result | None = None

    def step(self, description: str) -> None:
        """Announce an E2E scenario step and apply optional slowmo pacing."""
        if self._slowmo_ms > 0:
            print(f"  [FW-E2E-CLI] {description}", flush=True)
            time.sleep(self._slowmo_ms / 1000.0)

    def run_pac(self, *, args: list[str]) -> Result:
        """Invoke the root ``pac`` Click CLI with the provided argument list.

        Args:
            args: CLI arguments excluding the ``pac`` executable name.

        Returns:
            Click ``Result`` capturing exit code and output.
        """
        self._last_result = self._runner.invoke(cli, args)
        return self._last_result

    def assert_exit_code(self, *, code: int) -> None:
        """Assert that the most recent CLI invocation exited with ``code``."""
        assert self._last_result is not None, "No CLI command has been executed yet."
        assert self._last_result.exit_code == code, (
            f"Expected exit code {code}, got {self._last_result.exit_code}. Output:\n{self._last_result.output}"
        )

    @property
    def exit_code(self) -> int:
        """Return the exit code of the most recent CLI invocation."""
        assert self._last_result is not None, "No CLI command has been executed yet."
        return self._last_result.exit_code

    @property
    def stdout(self) -> str:
        """Return the captured output of the most recent CLI invocation."""
        assert self._last_result is not None, "No CLI command has been executed yet."
        return self._last_result.output

    @property
    def sandbox_root(self) -> Path:
        """Return the root path of the isolated CLI sandbox."""
        return self._tmp_path

    @property
    def schemas_dir(self) -> Path:
        """Return a sandbox path for exported JSON/YAML schemas."""
        return self._tmp_path / "exported_schemas"

    def write_yaml_file(self, *, relative_path: str, payload: dict[str, Any]) -> Path:
        """Write a YAML file inside the sandbox directory and return its path.

        Args:
            relative_path: File path relative to ``sandbox_root``.
            payload: Dictionary payload to serialize as YAML.

        Returns:
            Path to the written YAML file.
        """
        target = self._tmp_path / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8", newline="\n")
        return target
