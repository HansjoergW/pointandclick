"""Meta-compliance test verifying tool configurations in pyproject.toml against engineering guidelines.

Verifies that tool checks declared as Type: Tool in docs/engineering/guidelines/ (Ruff rules,
complexity/branch/nesting limits, zero positional arguments, formatting, and Pyright) are actively
enforced in pyproject.toml without forbidden shadowed ignores.
"""

import tomllib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"


def _load_pyproject() -> dict[str, object]:
    with PYPROJECT_PATH.open("rb") as f:
        return tomllib.load(f)


@pytest.mark.compliance("CDE-PYT-001-C-01")
@pytest.mark.compliance("CDE-PYT-002-C-02")
@pytest.mark.compliance("CDE-PYT-003-C-01")
@pytest.mark.compliance("CDE-PYT-006-C-01")
@pytest.mark.compliance("CDE-PYT-006-C-02")
@pytest.mark.compliance("CDE-PYT-006-C-03")
@pytest.mark.compliance("CDE-PYT-006-C-04")
@pytest.mark.compliance("CDE-PYT-006-C-05")
@pytest.mark.compliance("CDE-PYT-007-C-01")
@pytest.mark.compliance("CDE-PYT-012-C-01")
@pytest.mark.compliance("CDE-PYT-012-C-02")
@pytest.mark.compliance("CDE-PYT-014-C-01")
@pytest.mark.compliance("CDE-TST-008-C-01")
def test_ruff_lint_configuration_enforces_guideline_rules() -> None:
    """Verifies that pyproject.toml enables mandatory lint rule sets, specific checks, and limit tables."""
    pyproject = _load_pyproject()
    tool_table = pyproject.get("tool")
    assert isinstance(tool_table, dict), "Missing [tool] table in pyproject.toml"

    ruff_table = tool_table.get("ruff")
    assert isinstance(ruff_table, dict), "Missing [tool.ruff] table in pyproject.toml"

    lint_table = ruff_table.get("lint")
    assert isinstance(lint_table, dict), "Missing [tool.ruff.lint] table in pyproject.toml"

    # Preview mode is required to enable PLR1702 (too-many-nested-blocks)
    assert lint_table.get("preview") is True, "tool.ruff.lint.preview must be true to enforce PLR1702"

    select = lint_table.get("select")
    assert isinstance(select, list), "tool.ruff.lint.select must be a list"
    select_set = set(select)

    # Core rule sets & explicit rules required by guidelines
    mandatory_select_rules = {
        "E",
        "F",
        "W",
        "I",
        "UP",
        "B",
        "SIM",
        "RUF",
        "complex-structure",  # CDE-PYT-006-C-01 (C901)
        "too-many-branches",  # CDE-PYT-006-C-03 (PLR0912)
        "too-many-statements",  # CDE-PYT-006-C-04 (PLR0915)
        "too-many-positional-arguments",  # CDE-PYT-006-C-02 & CDE-PYT-007-C-01 (PLR0917)
        "too-many-nested-blocks",  # CDE-PYT-006-C-05 (PLR1702)
        "PTH",  # CDE-PYT-014-C-01
        "verbose-raise",  # CDE-PYT-012-C-01 (TRY201)
        "error-instead-of-exception",  # CDE-PYT-012-C-02 (TRY400)
        "pytest-composite-assertion",  # CDE-TST-008-C-01 (PT018)
    }

    missing_select = mandatory_select_rules - select_set
    assert not missing_select, f"Missing mandatory rules in tool.ruff.lint.select: {sorted(missing_select)}"

    # Ensure none of the mandatory rules are shadowed in ignore
    ignore = lint_table.get("ignore", [])
    assert isinstance(ignore, list), "tool.ruff.lint.ignore must be a list"
    ignore_set = set(ignore)
    shadowed_rules = mandatory_select_rules.intersection(ignore_set)
    assert not shadowed_rules, f"Mandatory rules are shadowed in tool.ruff.lint.ignore: {sorted(shadowed_rules)}"

    # Verify mccabe limits
    mccabe_table = lint_table.get("mccabe")
    assert isinstance(mccabe_table, dict), "Missing [tool.ruff.lint.mccabe] table"
    assert mccabe_table.get("max-complexity", 999) <= 12, (
        "tool.ruff.lint.mccabe.max-complexity must be <= 12 (CDE-PYT-006-C-01)"
    )

    # Verify pylint limits
    pylint_table = lint_table.get("pylint")
    assert isinstance(pylint_table, dict), "Missing [tool.ruff.lint.pylint] table"
    assert pylint_table.get("max-positional-args", -1) == 0, (
        "tool.ruff.lint.pylint.max-positional-args must be 0 (CDE-PYT-006-C-02, CDE-PYT-007-C-01)"
    )
    assert pylint_table.get("max-branches", 999) <= 12, (
        "tool.ruff.lint.pylint.max-branches must be <= 12 (CDE-PYT-006-C-03)"
    )
    assert pylint_table.get("max-statements", 999) <= 50, (
        "tool.ruff.lint.pylint.max-statements must be <= 50 (CDE-PYT-006-C-04)"
    )
    assert pylint_table.get("max-nested-blocks", 999) <= 4, (
        "tool.ruff.lint.pylint.max-nested-blocks must be <= 4 (CDE-PYT-006-C-05)"
    )


@pytest.mark.compliance("CDE-PYT-002-C-03")
def test_ruff_format_configuration() -> None:
    """Verifies that Ruff formatting rules adhere to the project standard (120 line length, double quotes)."""
    pyproject = _load_pyproject()
    tool_table = pyproject.get("tool")
    assert isinstance(tool_table, dict), "Missing [tool] table in pyproject.toml"

    ruff_table = tool_table.get("ruff")
    assert isinstance(ruff_table, dict), "Missing [tool.ruff] table in pyproject.toml"

    assert ruff_table.get("line-length") == 120, "tool.ruff.line-length must be 120"

    format_table = ruff_table.get("format")
    assert isinstance(format_table, dict), "Missing [tool.ruff.format] table"
    assert format_table.get("quote-style") == "double", "tool.ruff.format.quote-style must be 'double'"


@pytest.mark.compliance("CDE-PYT-002-C-01")
@pytest.mark.compliance("CDE-TST-009-C-01")
def test_pyright_configuration_present() -> None:
    """Verifies that Pyright configuration is defined and pyright dependency is specified in pyproject.toml."""
    pyproject = _load_pyproject()
    tool_table = pyproject.get("tool")
    assert isinstance(tool_table, dict), "Missing [tool] table in pyproject.toml"

    # Pyright config table
    pyright_table = tool_table.get("pyright")
    assert isinstance(pyright_table, dict), "Missing [tool.pyright] table in pyproject.toml"
    extra_paths = pyright_table.get("extraPaths")
    assert isinstance(extra_paths, list), "[tool.pyright.extraPaths] must be a list"
    assert "src" in extra_paths, "extraPaths must contain 'src'"

    # Pyright dependency in poetry dev dependencies
    poetry_table = tool_table.get("poetry")
    assert isinstance(poetry_table, dict), "Missing [tool.poetry] table"
    group_table = poetry_table.get("group")
    assert isinstance(group_table, dict), "Missing [tool.poetry.group] table"
    dev_group = group_table.get("dev")
    assert isinstance(dev_group, dict), "Missing [tool.poetry.group.dev] table"
    dev_deps = dev_group.get("dependencies")
    assert isinstance(dev_deps, dict), "Missing dev dependencies table"
    assert "pyright" in dev_deps, "pyright must be listed in tool.poetry.group.dev.dependencies"
