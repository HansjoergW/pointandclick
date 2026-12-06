"""Unit tests for phase-aware transcript telemetry (active duration, native tokens, deduplication)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from tools.task_efficiency.parsers.telemetry import (
    compute_active_duration_s,
    compute_phase_telemetry,
    compute_tokens_per_100_churn,
    detect_shared_session_prefix_len,
    extract_native_tokens,
)
from tools.task_efficiency.parsers.transcript import TranscriptAnalyzer


def _jsonl(entries: list[dict[str, object]]) -> str:
    return "\n".join(json.dumps(e) for e in entries)


class TestActiveDuration:
    """Tests for compute_active_duration_s with idle-gap capping."""

    def test_caps_gaps_above_300s(self) -> None:
        entries = [
            {"step_index": 0, "created_at": "2026-12-05T10:00:00Z", "type": "USER_INPUT"},
            {"step_index": 1, "created_at": "2026-12-05T10:00:45Z", "type": "PLANNER_RESPONSE"},
            # 1 hour user break -> capped at 300s
            {"step_index": 2, "created_at": "2026-12-05T11:00:45Z", "type": "USER_INPUT"},
            {"step_index": 3, "created_at": "2026-12-05T11:01:15Z", "type": "PLANNER_RESPONSE"},
        ]
        # 45s + 300s + 30s = 375.0s
        assert compute_active_duration_s(entries=entries) == 375.0

    def test_returns_none_with_fewer_than_two_timestamps(self) -> None:
        assert compute_active_duration_s(entries=[]) is None
        assert compute_active_duration_s(entries=[{"step_index": 0, "created_at": "2026-12-05T10:00:00Z"}]) is None


class TestNativeTokenExtraction:
    """Tests for extract_native_tokens and churn normalization."""

    def test_extracts_exact_native_tokens(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "input_tokens": 1200,
                "output_tokens": 300,
                "cache_read_tokens": 5000,
            },
            {
                "step_index": 2,
                "type": "PLANNER_RESPONSE",
                "input_tokens": 800,
                "output_tokens": 200,
                "cache_read_tokens": 4000,
            },
        ]
        usage = extract_native_tokens(entries=entries)
        assert usage is not None
        assert usage.input_tokens == 2000
        assert usage.output_tokens == 500
        assert usage.cache_read_tokens == 9000
        assert usage.non_cached_tokens == 2500

    def test_returns_none_for_legacy_transcript_without_tokens(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT", "content": "hello"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "content": "world"},
        ]
        assert extract_native_tokens(entries=entries) is None

    def test_normalizes_tokens_per_100_churn_with_floor_50(self) -> None:
        # Below floor (10 lines) -> uses floor 50
        assert compute_tokens_per_100_churn(non_cached_tokens=2500, lines_added=10, lines_deleted=0) == 5000.0
        # Above floor (200 lines) -> uses 200
        assert compute_tokens_per_100_churn(non_cached_tokens=2500, lines_added=150, lines_deleted=50) == 1250.0
        assert compute_tokens_per_100_churn(non_cached_tokens=None, lines_added=150, lines_deleted=50) is None


class TestSharedSessionDeduplication:
    """Tests for shared-session prefix detection and non-double-counted telemetry."""

    def test_shared_session_deducts_prep_prefix_from_impl(self) -> None:
        prep_entries = [
            {"step_index": 0, "created_at": "2026-12-05T05:00:00Z", "type": "USER_INPUT"},
            {
                "step_index": 1,
                "created_at": "2026-12-05T05:00:30Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 1000,
                "output_tokens": 200,
                "cache_read_tokens": 3000,
            },
        ]
        impl_only_entries = [
            {"step_index": 2, "created_at": "2026-12-05T05:10:00Z", "type": "USER_INPUT"},
            {
                "step_index": 3,
                "created_at": "2026-12-05T05:11:00Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 1500,
                "output_tokens": 500,
                "cache_read_tokens": 6000,
            },
        ]
        full_main_entries = prep_entries + impl_only_entries

        assert detect_shared_session_prefix_len(prep_entries=prep_entries, impl_entries=full_main_entries) == 2

        telemetry = compute_phase_telemetry(
            main_content=_jsonl(full_main_entries),
            prep_content=_jsonl(prep_entries),
            lines_added=100,
            lines_deleted=0,
        )
        assert telemetry.shared_session_overlap_steps == 2
        assert telemetry.prep_active_duration_s == 30.0
        assert telemetry.impl_active_duration_s == 60.0
        assert telemetry.prep_input_tokens == 1000
        assert telemetry.prep_output_tokens == 200
        assert telemetry.prep_cache_read_tokens == 3000
        assert telemetry.impl_input_tokens == 1500
        assert telemetry.impl_output_tokens == 500
        assert telemetry.impl_cache_read_tokens == 6000
        assert telemetry.impl_tokens_per_100_churn == 2000.0
        assert telemetry.total_tokens_per_100_churn == 3200.0

    def test_distinct_sessions_have_zero_overlap(self) -> None:
        prep_entries = [
            {"step_index": 0, "created_at": "2026-12-04T09:00:00Z", "type": "USER_INPUT"},
            {
                "step_index": 1,
                "created_at": "2026-12-04T09:01:00Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 500,
                "output_tokens": 100,
                "cache_read_tokens": 1000,
            },
        ]
        impl_entries = [
            {"step_index": 0, "created_at": "2026-12-04T12:00:00Z", "type": "USER_INPUT"},
            {
                "step_index": 1,
                "created_at": "2026-12-04T12:02:00Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 900,
                "output_tokens": 100,
                "cache_read_tokens": 2000,
            },
        ]
        assert detect_shared_session_prefix_len(prep_entries=prep_entries, impl_entries=impl_entries) == 0

        telemetry = compute_phase_telemetry(
            main_content=_jsonl(impl_entries),
            prep_content=_jsonl(prep_entries),
            lines_added=100,
            lines_deleted=0,
        )
        assert telemetry.shared_session_overlap_steps == 0
        assert telemetry.prep_active_duration_s == 60.0
        assert telemetry.impl_active_duration_s == 120.0
        assert telemetry.impl_input_tokens == 900
        assert telemetry.prep_input_tokens == 500

    def test_transcript_analyzer_populates_telemetry_fields(self, tmp_path: Path) -> None:
        prep_zip = tmp_path / "TASK-999-preparation-logs.zip"
        main_zip = tmp_path / "TASK-999-logs.zip"

        prep_entries = [
            {"step_index": 0, "created_at": "2026-12-06T10:00:00Z", "type": "USER_INPUT"},
            {
                "step_index": 1,
                "created_at": "2026-12-06T10:00:20Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 400,
                "output_tokens": 100,
                "cache_read_tokens": 800,
            },
        ]
        main_entries = [
            *prep_entries,
            {"step_index": 2, "created_at": "2026-12-06T10:05:00Z", "type": "USER_INPUT"},
            {
                "step_index": 3,
                "created_at": "2026-12-06T10:05:40Z",
                "type": "PLANNER_RESPONSE",
                "input_tokens": 600,
                "output_tokens": 200,
                "cache_read_tokens": 1200,
            },
        ]
        with zipfile.ZipFile(prep_zip, "w") as zf:
            zf.writestr("transcript.jsonl", _jsonl(prep_entries))
        with zipfile.ZipFile(main_zip, "w") as zf:
            zf.writestr("transcript.jsonl", _jsonl(main_entries))

        report = TranscriptAnalyzer(archive_path=main_zip, preparation_archive_path=prep_zip).analyze()
        assert report is not None
        assert report.shared_session_overlap_steps == 2
        assert report.prep_active_duration_s == 20.0
        assert report.impl_active_duration_s == 40.0
        assert report.prep_input_tokens == 400
        assert report.impl_input_tokens == 600
