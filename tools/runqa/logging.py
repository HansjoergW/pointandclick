"""Logging utilities for the QA runner harness."""

from pathlib import Path

LOG_FILE_PATH: Path = Path("build") / "qa_last_run.log"


def append_to_raw_log(*, content: str, mode: str = "a") -> None:
    """Append or write content to the persistent raw log file.

    Args:
        content: String payload to write into the log file.
        mode: File open mode (default: "a" for append, or "w" to truncate/initialize).
    """
    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE_PATH.open(mode, encoding="utf-8", errors="replace", newline="\n") as f:
        f.write(content)
