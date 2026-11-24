"""Domain models and data structures for the QA runner harness."""

from dataclasses import dataclass
from typing import Literal

CheckLane = Literal["parallel", "gui_serial"]


@dataclass(frozen=True, kw_only=True)
class CheckSpec:
    """Declarative specification of a single QA verification check.

    Attributes:
        name: Human-readable name of the QA check.
        command: Subprocess command argument list.
        cwd: Working directory for subprocess execution.
        lane: Scheduling lane ('parallel' for independent read-only checks,
            'gui_serial' for OpenGL/Qt suites that must not run concurrently).
    """

    name: str
    command: list[str]
    cwd: str = "."
    lane: CheckLane = "parallel"


@dataclass(kw_only=True)
class CheckResult:
    """Result of a single QA check.

    Attributes:
        name: Human-readable name of the QA check.
        passed: Whether the check completed successfully (exit code 0).
        return_code: Process return code.
        raw_output: Unfiltered stdout and stderr combined.
        diagnostics: Filtered, high-signal failure diagnostic summary or None.
        log_block: Complete formatted header + raw output block for persistent logging.
        duration_seconds: Measured wall-clock execution duration in seconds.
    """

    name: str
    passed: bool
    return_code: int
    raw_output: str = ""
    diagnostics: str | None = None
    log_block: str = ""
    duration_seconds: float = 0.0
