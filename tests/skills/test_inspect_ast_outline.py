"""Functional tests for inspect_ast outline command and auto-resolving symbol lookups."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "inspect-ast" / "scripts" / "inspect_ast.py"


def run_inspect(*args: str) -> subprocess.CompletedProcess[str]:
    """Execute inspect_ast.py via poetry run with captured output."""
    cmd = [sys.executable, str(SCRIPT_PATH), *args]
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def test_inspect_ast_outline_file_path(tmp_path: Path) -> None:
    """Verify 'outline' subcommand extracts module docstring, constants, classes, and functions."""
    sample_file = tmp_path / "sample_mod.py"
    sample_file.write_text(
        '"""Sample module summary for test.\n\nMore details here.\n"""\n\n'
        "MAX_RETRIES = 5\n"
        "ConfigType = dict[str, str]\n\n"
        "class FirstService:\n"
        '    """Service one docstring."""\n'
        "    def run(self) -> None:\n"
        "        pass\n\n"
        "class SecondService(FirstService):\n"
        "    pass\n\n"
        "def helper_func(x: int) -> str:\n"
        '    """Helper docstring summary."""\n'
        "    return str(x)\n\n"
        "async def async_worker() -> None:\n"
        "    pass\n",
        encoding="utf-8",
    )

    res = run_inspect("outline", str(sample_file))
    assert res.returncode == 0
    output = res.stdout

    assert f"### Module Outline: `{sample_file}`" in output
    assert "Sample module summary for test." in output
    assert "`MAX_RETRIES`" in output
    assert "**`class FirstService`**" in output
    assert "Service one docstring." in output
    assert "**`class SecondService(FirstService)`**" in output
    assert "**`def helper_func(...)`**" in output
    assert "Helper docstring summary." in output
    assert "**`async def async_worker(...)`**" in output


def test_inspect_ast_outline_dotted_module() -> None:
    """Verify 'outline' subcommand resolves dotted module path notation."""
    res = run_inspect("outline", "pacframework.exceptions")
    assert res.returncode == 0
    assert "### Module Outline:" in res.stdout
    assert "EngineError" in res.stdout


def test_inspect_ast_outline_empty_module(tmp_path: Path) -> None:
    """Verify 'outline' handles empty Python file gracefully."""
    empty_file = tmp_path / "empty_mod.py"
    empty_file.write_text("", encoding="utf-8")

    res = run_inspect("outline", str(empty_file))
    assert res.returncode == 0
    assert "No top-level classes or functions found." in res.stdout


def test_inspect_ast_symbol_single_arg_auto_resolution() -> None:
    """Verify single-argument 'symbol <SymbolName>' auto-resolves file path via code_index.json."""
    res = run_inspect("symbol", "EngineError")
    assert res.returncode == 0
    assert "### Symbol: `EngineError`" in res.stdout
    assert "exceptions.py" in res.stdout
