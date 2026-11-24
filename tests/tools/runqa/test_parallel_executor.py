"""Unit tests for two-lane parallel QA executor and buffered run_check behavior."""

import sys
import threading
import time

from tools.runqa.executor import execute_check_suite
from tools.runqa.models import CheckResult, CheckSpec
from tools.runqa.runner import run_check


def test_execute_check_suite_preserves_deterministic_order_despite_reversed_completion() -> None:
    """Results match input CheckSpec order even when earlier checks finish slower."""
    checks = [
        CheckSpec(name="slow-first", command=["0.12"]),
        CheckSpec(name="fast-second", command=["0.01"]),
        CheckSpec(name="medium-third", command=["0.05"]),
    ]

    def fake_runner(
        *, name: str, command: list[str], cwd: str, verbose: bool, separator: str, emit_output: bool
    ) -> CheckResult:
        assert emit_output is False
        time.sleep(float(command[0]))
        return CheckResult(
            name=name, passed=True, return_code=0, log_block=f"LOG:{name}\n", duration_seconds=float(command[0])
        )

    results = execute_check_suite(checks=checks, serial=False, max_workers=3, runner_fn=fake_runner)
    assert [r.name for r in results] == ["slow-first", "fast-second", "medium-third"]
    assert [r.log_block for r in results] == ["LOG:slow-first\n", "LOG:fast-second\n", "LOG:medium-third\n"]


def test_execute_check_suite_runs_parallel_checks_concurrently() -> None:
    """Parallel lane checks overlap in execution."""
    checks = [
        CheckSpec(name="p1", command=[]),
        CheckSpec(name="p2", command=[]),
    ]
    barrier = threading.Barrier(2, timeout=2.0)

    def fake_runner(
        *, name: str, command: list[str], cwd: str, verbose: bool, separator: str, emit_output: bool
    ) -> CheckResult:
        barrier.wait()
        return CheckResult(name=name, passed=True, return_code=0)

    results = execute_check_suite(checks=checks, serial=False, max_workers=2, runner_fn=fake_runner)
    assert [r.name for r in results] == ["p1", "p2"]


def test_execute_check_suite_serializes_gui_lane_while_running_parallel_lane() -> None:
    """GUI lane checks never overlap with each other, while parallel checks run concurrently."""
    checks = [
        CheckSpec(name="gui-1", command=[], lane="gui_serial"),
        CheckSpec(name="gui-2", command=[], lane="gui_serial"),
        CheckSpec(name="par-1", command=[], lane="parallel"),
    ]
    gui_active = 0
    gui_overlap_detected = False
    gui_order: list[str] = []
    lock = threading.Lock()
    gui1_started = threading.Event()
    par1_saw_gui1_running = False

    def fake_runner(
        *, name: str, command: list[str], cwd: str, verbose: bool, separator: str, emit_output: bool
    ) -> CheckResult:
        nonlocal gui_active, gui_overlap_detected, par1_saw_gui1_running
        if name.startswith("gui-"):
            with lock:
                gui_active += 1
                if gui_active > 1:
                    gui_overlap_detected = True
                gui_order.append(name)
            if name == "gui-1":
                gui1_started.set()
            time.sleep(0.06)
            with lock:
                gui_active -= 1
        else:
            par1_saw_gui1_running = gui1_started.wait(timeout=2.0)
        return CheckResult(name=name, passed=True, return_code=0)

    results = execute_check_suite(checks=checks, serial=False, max_workers=3, runner_fn=fake_runner)
    assert not gui_overlap_detected
    assert gui_order == ["gui-1", "gui-2"]
    assert par1_saw_gui1_running
    assert [r.name for r in results] == ["gui-1", "gui-2", "par-1"]


def test_execute_check_suite_serial_mode_runs_strictly_sequentially() -> None:
    """Serial mode runs all checks one-by-one in exact input order."""
    checks = [
        CheckSpec(name="c1", command=[], lane="parallel"),
        CheckSpec(name="c2", command=[], lane="gui_serial"),
        CheckSpec(name="c3", command=[], lane="parallel"),
    ]
    execution_order: list[str] = []

    def fake_runner(
        *, name: str, command: list[str], cwd: str, verbose: bool, separator: str, emit_output: bool
    ) -> CheckResult:
        execution_order.append(name)
        return CheckResult(name=name, passed=True, return_code=0)

    results = execute_check_suite(checks=checks, serial=True, runner_fn=fake_runner)
    assert execution_order == ["c1", "c2", "c3"]
    assert [r.name for r in results] == ["c1", "c2", "c3"]


def test_run_check_emit_output_false_buffers_without_side_effects(capsys) -> None:
    """run_check with emit_output=False captures log_block and duration without printing."""
    res = run_check(
        name="Echo Check",
        command=[sys.executable, "-c", "print('hello buffered')"],
        cwd=".",
        emit_output=False,
    )
    captured = capsys.readouterr()
    assert captured.out == ""
    assert res.passed is True
    assert "hello buffered" in res.raw_output
    assert "Echo Check" in res.log_block
    assert res.duration_seconds >= 0.0
