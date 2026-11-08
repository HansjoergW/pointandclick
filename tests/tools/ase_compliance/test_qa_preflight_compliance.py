"""Unit tests for QA preflight integration with ase-compliance."""

import sys

from tools.runqa.runner import build_check_suite


def test_build_check_suite_includes_ase_compliance_in_preflight() -> None:
    suite = build_check_suite(is_preflight=True, demo_python=sys.executable)
    check_names = [name for name, _, _ in suite]
    assert "ASE Static Compliance Check" in check_names

    # Verify command execution arguments
    compliance_check = next(item for item in suite if item[0] == "ASE Static Compliance Check")
    cmd = compliance_check[1]
    assert "-m" in cmd
    assert "tools.ase_compliance" in cmd
    assert "check" in cmd


def test_build_check_suite_includes_ase_compliance_in_full_run() -> None:
    suite = build_check_suite(is_preflight=False, demo_python=sys.executable)
    check_names = [name for name, _, _ in suite]
    assert "ASE Static Compliance Check" in check_names

