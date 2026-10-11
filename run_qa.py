"""QA Check — Runs all quality checks for the Point & Click Adventure project.

This script acts as a lean CLI forwarding shim to the modular `tools.runqa` package.

Usage:
    poetry run python run_qa.py [--preflight | --verbose | --json | --check-only]
"""

from tools.runqa import (
    CheckResult,
    main,
    parse_coverage_output,
    parse_pyright_output,
    parse_pytest_compliance_output,
    parse_pytest_functional_output,
    parse_pytest_output,
    parse_ruff_output,
)

__all__ = [
    "CheckResult",
    "main",
    "parse_coverage_output",
    "parse_pyright_output",
    "parse_pytest_compliance_output",
    "parse_pytest_functional_output",
    "parse_pytest_output",
    "parse_ruff_output",
]

if __name__ == "__main__":
    main()
