"""Functional unit tests for newly added inspect_ast commands: map, modules, imports, impact."""

from __future__ import annotations

import subprocess
import sys

from tests.support.paths import REPO_ROOT

SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "inspect-ast" / "scripts" / "inspect_ast.py"


def run_inspect(*args: str) -> subprocess.CompletedProcess[str]:
    """Execute inspect_ast.py with arguments."""
    cmd = [sys.executable, str(SCRIPT_PATH), *args]
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def test_inspect_ast_map_all() -> None:
    """Verify 'map' command outputs high-level subsystem groups and packages."""
    res = run_inspect("map")
    assert res.returncode == 0
    assert "### 1. Framework Core Subsystems" in res.stdout
    assert "### 4. Scene Designer Tooling" in res.stdout
    assert "canvaspane" in res.stdout


def test_inspect_ast_map_filtered() -> None:
    """Verify 'map <package>' filters output to rows matching the specified package."""
    res = run_inspect("map", "canvaspane")
    assert res.returncode == 0
    assert "### Module Map for Package: `canvaspane`" in res.stdout
    assert "Scene Designer autonomous 3-pane canvas architecture package" in res.stdout


def test_inspect_ast_modules_forgiving_resolution() -> None:
    """Verify 'modules' command dynamically scans modules with forgiving path resolution."""
    # Test with loose subfolder name
    res = run_inspect("modules", "canvaspane")
    assert res.returncode == 0
    assert "### Package Modules: `src/pacdesigner/canvaspane`" in res.stdout
    assert "canvas_pane_widget.py" in res.stdout
    assert "pane_manager.py" in res.stdout

    # Test with dotted package path
    res_dotted = run_inspect("modules", "pacdesigner.canvaspane")
    assert res_dotted.returncode == 0
    assert "### Package Modules:" in res_dotted.stdout


def test_inspect_ast_imports_command() -> None:
    """Verify 'imports' command extracts module import dependencies."""
    res = run_inspect("imports", "canvas_pane_widget.py")
    assert res.returncode == 0
    assert "### Imports for" in res.stdout
    assert "PySide6" in res.stdout
    assert "CanvasPaneManager" in res.stdout


def test_inspect_ast_impact_command() -> None:
    """Verify 'impact' command finds call sites, attribute accesses, and fixtures."""
    res = run_inspect("impact", "CanvasPaneManager")
    assert res.returncode == 0
    assert "### Refactoring Impact for `CanvasPaneManager`" in res.stdout
    assert "Source Modules" in res.stdout
    assert "Test Suites & Fixtures" in res.stdout
    assert "canvas_pane_widget.py" in res.stdout
