"""Domain models and data structures for the QA runner harness."""

from dataclasses import dataclass


@dataclass(kw_only=True)
class CheckResult:
    """Result of a single QA check.

    Attributes:
        name: Human-readable name of the QA check.
        passed: Whether the check completed successfully (exit code 0).
        return_code: Process return code.
        raw_output: Unfiltered stdout and stderr combined.
        diagnostics: Filtered, high-signal failure diagnostic summary or None.
    """

    name: str
    passed: bool
    return_code: int
    raw_output: str = ""
    diagnostics: str | None = None
