"""QA Runner harness package for code quality, formatting, typing, and testing checks."""

from tools.runqa.cli import main
from tools.runqa.executor import execute_check_suite
from tools.runqa.logging import LOG_FILE_PATH, append_to_raw_log
from tools.runqa.models import CheckResult, CheckSpec
from tools.runqa.parsers import (
    parse_coverage_output,
    parse_pyright_output,
    parse_pytest_compliance_output,
    parse_pytest_functional_output,
    parse_pytest_output,
    parse_ruff_output,
)
from tools.runqa.prechecks import (
    auto_format_codebase,
    auto_update_code_index,
    auto_update_indices,
    auto_update_module_map,
    auto_update_test_index,
    run_quiet_prechecks,
)
from tools.runqa.reporter import SEPARATOR, format_json_report, print_summary_table
from tools.runqa.runner import (
    build_check_suite,
    get_demo_game_python,
    run_check,
    should_run_designer_e2e,
)

__all__ = [
    "LOG_FILE_PATH",
    "SEPARATOR",
    "CheckResult",
    "CheckSpec",
    "append_to_raw_log",
    "auto_format_codebase",
    "auto_update_code_index",
    "auto_update_indices",
    "auto_update_module_map",
    "auto_update_test_index",
    "build_check_suite",
    "execute_check_suite",
    "format_json_report",
    "get_demo_game_python",
    "main",
    "parse_coverage_output",
    "parse_pyright_output",
    "parse_pytest_compliance_output",
    "parse_pytest_functional_output",
    "parse_pytest_output",
    "parse_ruff_output",
    "print_summary_table",
    "run_check",
    "run_quiet_prechecks",
    "should_run_designer_e2e",
]
