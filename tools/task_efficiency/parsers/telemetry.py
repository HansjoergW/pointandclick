"""Phase-aware transcript telemetry: active duration, native tokens, and shared-session deduplication."""

from __future__ import annotations

import itertools
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any

DEFAULT_IDLE_CAP_S = 300.0
DEFAULT_CHURN_FLOOR = 50


@dataclass(frozen=True)
class TokenUsage:
    """Native token counts extracted from PLANNER_RESPONSE transcript entries."""

    input_tokens: int
    output_tokens: int
    cache_read_tokens: int

    @property
    def non_cached_tokens(self) -> int:
        """Return primary non-cached token total (input + output)."""
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True)
class PhaseTelemetry:
    """Combined phase-aware duration and token telemetry for a task."""

    prep_active_duration_s: float | None = None
    impl_active_duration_s: float | None = None
    prep_input_tokens: int | None = None
    prep_output_tokens: int | None = None
    prep_cache_read_tokens: int | None = None
    impl_input_tokens: int | None = None
    impl_output_tokens: int | None = None
    impl_cache_read_tokens: int | None = None
    impl_tokens_per_100_churn: float | None = None
    total_tokens_per_100_churn: float | None = None
    shared_session_overlap_steps: int = 0


def parse_transcript_entries(*, content: str) -> list[dict[str, Any]]:
    """Parse JSONL transcript text into a list of entry dictionaries.

    Args:
        content: Raw UTF-8 JSONL string from ``transcript.jsonl``.

    Returns:
        Ordered list of parsed JSON object entries.
    """
    entries: list[dict[str, Any]] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            entries.append(parsed)
    return entries


def _entry_identity(*, entry: dict[str, Any]) -> tuple[Any, Any, Any]:
    """Return canonical identity tuple for shared-session prefix matching."""
    return (entry.get("step_index"), entry.get("created_at"), entry.get("type"))


def detect_shared_session_prefix_len(
    *,
    prep_entries: list[dict[str, Any]],
    impl_entries: list[dict[str, Any]],
) -> int:
    """Detect the length of a shared-session prefix between prep and impl transcripts.

    Two transcripts are considered a shared session when their leading entries match on
    ``(step_index, created_at, type)``. Distinct sessions have different starting timestamps
    and return ``0``.

    Args:
        prep_entries: Parsed entries from ``TASK-*-preparation-logs.zip``.
        impl_entries: Parsed entries from ``TASK-*-logs.zip``.

    Returns:
        Number of leading ``impl_entries`` that overlap with ``prep_entries``.
    """
    if not prep_entries or not impl_entries:
        return 0
    limit = min(len(prep_entries), len(impl_entries))
    matched = 0
    for idx in range(limit):
        prep_id = _entry_identity(entry=prep_entries[idx])
        impl_id = _entry_identity(entry=impl_entries[idx])
        # Require non-null created_at so synthetic entries without timestamps don't false-match
        if prep_id[1] is None or impl_id[1] is None:
            break
        if prep_id == impl_id:
            matched += 1
        else:
            break
    return matched


def _parse_timestamp(*, raw: Any) -> datetime | None:
    """Parse an ISO-8601 timestamp string into a datetime object."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    normalized = raw.strip()
    if normalized.endswith("Z"):
        normalized = f"{normalized[:-1]}+00:00"
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def compute_active_duration_s(
    *,
    entries: list[dict[str, Any]],
    idle_cap_s: float = DEFAULT_IDLE_CAP_S,
) -> float | None:
    """Compute active execution duration in seconds with an inter-step idle-gap cap.

    Inter-step gaps greater than ``idle_cap_s`` are capped at ``idle_cap_s`` so user breaks
    do not distort active execution time.

    Args:
        entries: Ordered transcript entry dictionaries.
        idle_cap_s: Maximum seconds counted for any single inter-step gap.

    Returns:
        Total active duration in seconds (rounded to 1 decimal), or ``None`` if fewer
        than two valid timestamps are present.
    """
    timestamps: list[datetime] = []
    for entry in entries:
        ts = _parse_timestamp(raw=entry.get("created_at"))
        if ts is not None:
            timestamps.append(ts)

    if len(timestamps) < 2:
        return None

    total_s = 0.0
    for prev_ts, curr_ts in itertools.pairwise(timestamps):
        delta_s = (curr_ts - prev_ts).total_seconds()
        if delta_s > 0:
            total_s += min(delta_s, idle_cap_s)
    return round(total_s, 1)


def extract_native_tokens(*, entries: list[dict[str, Any]]) -> TokenUsage | None:
    """Extract exact native token totals from ``PLANNER_RESPONSE`` entries.

    Legacy transcripts without native ``input_tokens`` / ``output_tokens`` fields return
    ``None`` (no character-based estimation).

    Args:
        entries: Ordered transcript entry dictionaries.

    Returns:
        Aggregated ``TokenUsage`` if native token fields are present, else ``None``.
    """
    found_native = False
    total_input = 0
    total_output = 0
    total_cache_read = 0

    for entry in entries:
        if entry.get("type") != "PLANNER_RESPONSE":
            continue
        raw_in = entry.get("input_tokens")
        raw_out = entry.get("output_tokens")
        raw_cache = entry.get("cache_read_tokens")
        if isinstance(raw_in, int) or isinstance(raw_out, int):
            found_native = True
            if isinstance(raw_in, int):
                total_input += raw_in
            if isinstance(raw_out, int):
                total_output += raw_out
            if isinstance(raw_cache, int):
                total_cache_read += raw_cache

    if not found_native:
        return None
    return TokenUsage(
        input_tokens=total_input,
        output_tokens=total_output,
        cache_read_tokens=total_cache_read,
    )


def compute_tokens_per_100_churn(
    *,
    non_cached_tokens: int | None,
    lines_added: int,
    lines_deleted: int,
    churn_floor: int = DEFAULT_CHURN_FLOOR,
) -> float | None:
    """Normalize non-cached token consumption per 100 gross churned lines.

    Uses ``max(lines_added + lines_deleted, churn_floor)`` to prevent zero-churn spikes.

    Args:
        non_cached_tokens: Primary non-cached token count (``input + output``) or ``None``.
        lines_added: Gross lines added during the task.
        lines_deleted: Gross lines deleted during the task.
        churn_floor: Minimum gross churn denominator (default 50).

    Returns:
        Normalized tokens per 100 churned lines (rounded to 1 decimal), or ``None``.
    """
    if non_cached_tokens is None:
        return None
    denominator = max(lines_added + lines_deleted, churn_floor)
    return round((non_cached_tokens / denominator) * 100.0, 1)


def compute_phase_telemetry(
    *,
    main_content: str,
    prep_content: str | None,
    lines_added: int,
    lines_deleted: int,
    idle_cap_s: float = DEFAULT_IDLE_CAP_S,
    churn_floor: int = DEFAULT_CHURN_FLOOR,
) -> PhaseTelemetry:
    """Compute phase-aware active duration and native token telemetry with deduplication.

    When ``prep_content`` is a shared-session prefix of ``main_content``, the overlapping
    leading entries are excluded from implementation duration and token totals.

    Args:
        main_content: Raw JSONL content of ``TASK-*-logs.zip``.
        prep_content: Optional raw JSONL content of ``TASK-*-preparation-logs.zip``.
        lines_added: Gross lines added during the task.
        lines_deleted: Gross lines deleted during the task.
        idle_cap_s: Idle-gap cap in seconds for active duration.
        churn_floor: Minimum churn denominator for token normalization.

    Returns:
        Populated ``PhaseTelemetry`` snapshot.
    """
    impl_entries = parse_transcript_entries(content=main_content)
    prep_entries = parse_transcript_entries(content=prep_content) if prep_content is not None else []

    overlap_len = detect_shared_session_prefix_len(prep_entries=prep_entries, impl_entries=impl_entries)
    deduped_impl_entries = impl_entries[overlap_len:] if overlap_len > 0 else impl_entries

    prep_duration = (
        compute_active_duration_s(entries=prep_entries, idle_cap_s=idle_cap_s) if prep_content is not None else None
    )
    impl_duration = compute_active_duration_s(entries=deduped_impl_entries, idle_cap_s=idle_cap_s)

    prep_tokens = extract_native_tokens(entries=prep_entries) if prep_content is not None else None
    impl_tokens = extract_native_tokens(entries=deduped_impl_entries)

    impl_non_cached = impl_tokens.non_cached_tokens if impl_tokens is not None else None
    if prep_tokens is not None and impl_tokens is not None:
        total_non_cached: int | None = prep_tokens.non_cached_tokens + impl_tokens.non_cached_tokens
    elif impl_tokens is not None:
        total_non_cached = impl_tokens.non_cached_tokens
    elif prep_tokens is not None:
        total_non_cached = prep_tokens.non_cached_tokens
    else:
        total_non_cached = None

    return PhaseTelemetry(
        prep_active_duration_s=prep_duration,
        impl_active_duration_s=impl_duration,
        prep_input_tokens=prep_tokens.input_tokens if prep_tokens is not None else None,
        prep_output_tokens=prep_tokens.output_tokens if prep_tokens is not None else None,
        prep_cache_read_tokens=prep_tokens.cache_read_tokens if prep_tokens is not None else None,
        impl_input_tokens=impl_tokens.input_tokens if impl_tokens is not None else None,
        impl_output_tokens=impl_tokens.output_tokens if impl_tokens is not None else None,
        impl_cache_read_tokens=impl_tokens.cache_read_tokens if impl_tokens is not None else None,
        impl_tokens_per_100_churn=compute_tokens_per_100_churn(
            non_cached_tokens=impl_non_cached,
            lines_added=lines_added,
            lines_deleted=lines_deleted,
            churn_floor=churn_floor,
        ),
        total_tokens_per_100_churn=compute_tokens_per_100_churn(
            non_cached_tokens=total_non_cached,
            lines_added=lines_added,
            lines_deleted=lines_deleted,
            churn_floor=churn_floor,
        ),
        shared_session_overlap_steps=overlap_len,
    )
