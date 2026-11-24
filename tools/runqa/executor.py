"""Two-lane concurrent check executor for tools.runqa."""

import os
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor

from tools.runqa.models import CheckResult, CheckSpec
from tools.runqa.reporter import SEPARATOR
from tools.runqa.runner import run_check

CheckRunnerFn = Callable[..., CheckResult]


def _default_worker_count(*, task_count: int) -> int:
    """Compute a sensible bounded default thread pool size for subprocess workers."""
    cpu_count = os.cpu_count() or 4
    return max(1, min(task_count, max(4, cpu_count)))


def _run_serial_lane(
    *,
    indexed_specs: list[tuple[int, CheckSpec]],
    runner_fn: CheckRunnerFn,
    separator: str,
) -> list[tuple[int, CheckResult]]:
    """Execute a sequence of checks strictly one after another in order."""
    lane_results: list[tuple[int, CheckResult]] = []
    for idx, spec in indexed_specs:
        res = runner_fn(
            name=spec.name,
            command=spec.command,
            cwd=spec.cwd,
            verbose=False,
            separator=separator,
            emit_output=False,
        )
        lane_results.append((idx, res))
    return lane_results


def execute_check_suite(
    *,
    checks: list[CheckSpec],
    serial: bool = False,
    max_workers: int | None = None,
    separator: str = SEPARATOR,
    runner_fn: CheckRunnerFn = run_check,
) -> list[CheckResult]:
    """Execute QA checks in serial or two-lane parallel mode with deterministic result ordering.

    In parallel mode, checks with ``lane == "gui_serial"`` execute sequentially
    inside a single chained worker task to avoid Windows Qt/OpenGL contention,
    while all ``lane == "parallel"`` checks execute concurrently alongside them.
    Every worker runs with ``emit_output=False`` so logs and diagnostics are
    buffered and flushed deterministically by the caller on the main thread.

    Args:
        checks: Ordered list of CheckSpec entries from ``build_check_suite``.
        serial: If True, execute every check sequentially in input order.
        max_workers: Optional cap on worker thread count for parallel mode.
        separator: Visual separator string passed to ``runner_fn``.
        runner_fn: Injectable check execution callable (defaults to ``run_check``).

    Returns:
        List of CheckResult objects in the exact same order as ``checks``.
    """
    if not checks:
        return []

    if serial or len(checks) == 1:
        return [
            runner_fn(
                name=spec.name,
                command=spec.command,
                cwd=spec.cwd,
                verbose=False,
                separator=separator,
                emit_output=False,
            )
            for spec in checks
        ]

    parallel_items: list[tuple[int, CheckSpec]] = []
    gui_serial_items: list[tuple[int, CheckSpec]] = []
    for idx, spec in enumerate(checks):
        if spec.lane == "gui_serial":
            gui_serial_items.append((idx, spec))
        else:
            parallel_items.append((idx, spec))

    ordered_results: list[CheckResult | None] = [None] * len(checks)
    total_tasks = len(parallel_items) + (1 if gui_serial_items else 0)
    worker_count = (
        max_workers if max_workers is not None and max_workers > 0 else _default_worker_count(task_count=total_tasks)
    )

    with ThreadPoolExecutor(max_workers=worker_count) as pool:
        gui_future: Future[list[tuple[int, CheckResult]]] | None = None
        if gui_serial_items:
            gui_future = pool.submit(
                _run_serial_lane,
                indexed_specs=gui_serial_items,
                runner_fn=runner_fn,
                separator=separator,
            )

        parallel_futures: list[tuple[int, Future[CheckResult]]] = [
            (
                idx,
                pool.submit(
                    runner_fn,
                    name=spec.name,
                    command=spec.command,
                    cwd=spec.cwd,
                    verbose=False,
                    separator=separator,
                    emit_output=False,
                ),
            )
            for idx, spec in parallel_items
        ]

        for idx, future in parallel_futures:
            ordered_results[idx] = future.result()

        if gui_future is not None:
            for idx, result in gui_future.result():
                ordered_results[idx] = result

    return [res for res in ordered_results if res is not None]
