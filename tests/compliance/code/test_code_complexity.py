"""Compliance tests for Python coding complexity and metrics rules."""

import tomllib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"


@pytest.mark.compliance(rule="CDE-PYT-006", check="CDE-PYT-006-C-06")
@pytest.mark.compliance(rule="CDE-PYT-007", check="CDE-PYT-007-C-02")
def test_ruff_complexity_and_metrics_configuration() -> None:
    """Verifies that pyproject.toml configures Ruff complexity rules and metrics thresholds."""
    assert PYPROJECT_PATH.exists(), f"Missing pyproject.toml at {PYPROJECT_PATH}"

    with Path(PYPROJECT_PATH).open("rb") as f:
        data = tomllib.load(f)

    ruff_lint = data.get("tool", {}).get("ruff", {}).get("lint", {})
    selected_rules = set(ruff_lint.get("select", []))

    # Verify rule sets including preview PLR1702 (accept either rule code or human-readable alias)
    alias_to_code = {
        "complex-structure": "C901",
        "too-many-branches": "PLR0912",
        "too-many-arguments": "PLR0913",
        "too-many-statements": "PLR0915",
        "too-many-positional-arguments": "PLR0917",
        "too-many-nested-blocks": "PLR1702",
    }
    canonical_selected = {alias_to_code.get(rule, rule) for rule in selected_rules}

    expected_rules = {"C901", "PLR0912", "PLR0913", "PLR0915", "PLR0917", "PLR1702"}
    assert expected_rules.issubset(canonical_selected), (
        f"pyproject.toml [tool.ruff.lint].select missing required metrics rules: {expected_rules - canonical_selected}"
    )

    # Verify preview is enabled for PLR1702
    assert ruff_lint.get("preview") is True, "Expected preview = true in [tool.ruff.lint] for PLR1702"

    # Verify McCabe complexity threshold <= 12
    mccabe_config = ruff_lint.get("mccabe", {})
    max_complexity = mccabe_config.get("max-complexity")
    assert max_complexity is not None, "Expected max-complexity setting in [tool.ruff.lint.mccabe]"
    assert max_complexity <= 12, f"Expected max-complexity <= 12 in [tool.ruff.lint.mccabe], got {max_complexity}"

    # Verify Pylint thresholds
    pylint_config = ruff_lint.get("pylint", {})
    max_args = pylint_config.get("max-args")
    max_pos_args = pylint_config.get("max-positional-args")
    max_branches = pylint_config.get("max-branches")
    max_statements = pylint_config.get("max-statements")
    max_nested_blocks = pylint_config.get("max-nested-blocks")

    assert max_args is not None, "Expected max-args setting"
    assert max_args <= 5, f"Expected max-args <= 5, got {max_args}"
    assert max_pos_args is not None, "Expected max-positional-args setting"
    assert max_pos_args == 0, f"Expected max-positional-args == 0, got {max_pos_args}"
    assert max_branches is not None, "Expected max-branches setting"
    assert max_branches <= 12, f"Expected max-branches <= 12, got {max_branches}"
    assert max_statements is not None, "Expected max-statements setting"
    assert max_statements <= 50, f"Expected max-statements <= 50, got {max_statements}"
    assert max_nested_blocks is not None, "Expected max-nested-blocks setting"
    assert max_nested_blocks <= 4, f"Expected max-nested-blocks <= 4, got {max_nested_blocks}"
