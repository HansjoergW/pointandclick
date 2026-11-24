"""Unit tests for QA preflight integration with ase-compliance and CheckSpec lanes."""

import sys

from tools.runqa.runner import build_check_suite


def test_build_check_suite_includes_ase_compliance_in_preflight() -> None:
    suite = build_check_suite(is_preflight=True, demo_python=sys.executable)
    check_names = [spec.name for spec in suite]
    assert "ASE Static Compliance Check" in check_names

    compliance_check = next(spec for spec in suite if spec.name == "ASE Static Compliance Check")
    assert "-m" in compliance_check.command
    assert "tools.ase_compliance" in compliance_check.command
    assert "check" in compliance_check.command
    assert all(spec.lane == "parallel" for spec in suite)


def test_build_check_suite_includes_ase_compliance_and_gui_lanes_in_full_run() -> None:
    suite = build_check_suite(is_preflight=False, demo_python=sys.executable)
    check_names = [spec.name for spec in suite]
    assert "ASE Static Compliance Check" in check_names

    func_spec = next(spec for spec in suite if spec.name == "Pytest Functional (Framework)")
    assert "--ignore=tests/functional/e2e/pacdesigner" in func_spec.command
    assert "-n" in func_spec.command
    assert "loadscope" in func_spec.command
    assert func_spec.lane == "gui_serial"

    serial_suite = build_check_suite(is_preflight=False, demo_python=sys.executable, serial=True)
    serial_func_spec = next(spec for spec in serial_suite if spec.name == "Pytest Functional (Framework)")
    assert "-n" not in serial_func_spec.command

    e2e_specs = [spec for spec in suite if spec.name == "Pytest E2E (Scene Designer)"]
    if e2e_specs:
        assert e2e_specs[0].lane == "gui_serial"
