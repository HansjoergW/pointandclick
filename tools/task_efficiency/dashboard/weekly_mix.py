"""Pure ISO-weekly task-type mix aggregation for the Overview dashboard."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Any

TASK_TYPE_ORDER: tuple[str, ...] = (
    "HARNESS_OPTIMIZATION",
    "FEATURE_IMPLEMENTATION",
    "BUG_FIX",
    "REFACTORING",
    "GENERAL",
)
_KNOWN_TASK_TYPES: frozenset[str] = frozenset(TASK_TYPE_ORDER)
_HARNESS_TYPE = "HARNESS_OPTIMIZATION"


def _extract_iso_week(*, task: dict[str, Any]) -> str | None:
    """Parse a task's date or commit timestamp into an ISO week key (``YYYY-Www``).

    Args:
        task: Dashboard task dictionary containing ``date`` and/or ``commit_timestamp``.

    Returns:
        ISO week string such as ``"2026-W52"``, or ``None`` if no valid date is present.
    """
    raw_date = str(task.get("date") or "").strip()
    raw_date = str(task.get("commit_timestamp") or "").strip()[:10] if len(raw_date) < 10 else raw_date[:10]
    if len(raw_date) != 10:
        return None
    try:
        parsed = date.fromisoformat(raw_date)
    except ValueError:
        return None
    iso = parsed.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def _normalize_task_type(*, raw_type: object) -> str:
    """Normalize a raw ``task_type`` string into one of ``TASK_TYPE_ORDER``.

    Args:
        raw_type: Raw ``task_type`` value from a task record.

    Returns:
        Canonical task type string; unknown or empty values fall back to ``"GENERAL"``.
    """
    normalized = str(raw_type or "").strip().upper()
    return normalized if normalized in _KNOWN_TASK_TYPES else "GENERAL"


def _empty_summary() -> dict[str, Any]:
    """Return an empty summary dictionary when no dated tasks are available."""
    return {
        "total_dated_tasks": 0,
        "overall_harness_count": 0,
        "overall_non_harness_count": 0,
        "overall_harness_pct": None,
        "last_4w_weeks": [],
        "last_4w_total": 0,
        "last_4w_harness_count": 0,
        "last_4w_harness_pct": None,
        "delta_pp": None,
    }


def compute_weekly_task_mix(
    *,
    tasks: list[dict[str, Any]],
    rolling_window: int = 4,
) -> dict[str, Any]:
    """Aggregate completed tasks by ISO week into Harness vs. Non-Harness and 5-type shares.

    Args:
        tasks: Sequence of dashboard task dictionaries (each with ``date`` and ``task_type``).
        rolling_window: Number of trailing ISO weeks used for the rolling Harness % average
            and the recent-vs-overall summary KPI (must be >= 1).

    Returns:
        JSON-serializable dictionary containing ``summary`` and chronologically ordered ``weeks``.
    """
    window = max(1, rolling_window)
    buckets: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(TASK_TYPE_ORDER, 0))

    for task in tasks:
        week_key = _extract_iso_week(task=task)
        if week_key is None:
            continue
        task_type = _normalize_task_type(raw_type=task.get("task_type"))
        buckets[week_key][task_type] += 1

    if not buckets:
        return {"summary": _empty_summary(), "weeks": []}

    sorted_weeks = sorted(buckets.keys())
    weeks_payload: list[dict[str, Any]] = []
    harness_pct_history: list[float] = []

    total_dated = 0
    overall_harness = 0

    for week_key in sorted_weeks:
        counts = buckets[week_key]
        total = sum(counts.values())
        harness_count = counts[_HARNESS_TYPE]
        non_harness_count = total - harness_count
        harness_pct = round((harness_count / total) * 100.0, 1)
        non_harness_pct = round(100.0 - harness_pct, 1)

        harness_pct_history.append(harness_pct)
        trailing = harness_pct_history[-window:]
        rolling_pct = round(sum(trailing) / len(trailing), 1)

        pcts = {t: round((counts[t] / total) * 100.0, 1) for t in TASK_TYPE_ORDER}

        weeks_payload.append(
            {
                "week": week_key,
                "total": total,
                "harness_count": harness_count,
                "non_harness_count": non_harness_count,
                "harness_pct": harness_pct,
                "non_harness_pct": non_harness_pct,
                "harness_rolling_4w_pct": rolling_pct,
                "counts": dict(counts),
                "pcts": pcts,
            }
        )
        total_dated += total
        overall_harness += harness_count

    overall_harness_pct = round((overall_harness / total_dated) * 100.0, 1)
    recent_entries = weeks_payload[-window:]
    recent_total = sum(int(entry["total"]) for entry in recent_entries)
    recent_harness = sum(int(entry["harness_count"]) for entry in recent_entries)
    recent_harness_pct = round((recent_harness / recent_total) * 100.0, 1)
    delta_pp = round(recent_harness_pct - overall_harness_pct, 1)

    return {
        "summary": {
            "total_dated_tasks": total_dated,
            "overall_harness_count": overall_harness,
            "overall_non_harness_count": total_dated - overall_harness,
            "overall_harness_pct": overall_harness_pct,
            "last_4w_weeks": [str(entry["week"]) for entry in recent_entries],
            "last_4w_total": recent_total,
            "last_4w_harness_count": recent_harness,
            "last_4w_harness_pct": recent_harness_pct,
            "delta_pp": delta_pp,
        },
        "weeks": weeks_payload,
    }
