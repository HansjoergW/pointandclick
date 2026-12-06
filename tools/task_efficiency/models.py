"""Data models for task efficiency and execution audit reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class FileInspectionStat:
    """Statistics for an individual inspected file."""

    file_path: str
    inspection_count: int


@dataclass
class TaskEfficiencyReport:
    """Comprehensive efficiency metrics and heuristic recommendations for a single task."""

    task_id: str
    total_steps: int
    user_turns: int
    planner_turns: int
    total_tool_calls: int
    tool_frequencies: dict[str, int]
    top_inspected_files: list[FileInspectionStat]
    failed_commands_count: int
    orientation_tool_calls_before_first_edit: int
    prep_tool_calls: int = 0
    impl_tool_calls: int = 0
    prep_user_turns: int = 0
    impl_user_turns: int = 0
    prep_orientation_calls: int = 0
    impl_orientation_calls: int = 0
    prep_failed_commands_count: int = 0
    impl_failed_commands_count: int = 0
    prep_failed_edits_count: int = 0
    impl_failed_edits_count: int = 0
    has_separate_prep_log: bool = False
    code_index_inspections: int = 0
    test_index_inspections: int = 0
    module_map_inspections: int = 0
    skill_consultations: dict[str, int] = field(default_factory=dict)
    efficiency_script_invocations: dict[str, int] = field(default_factory=dict)
    mcp_tool_calls: dict[str, int] = field(default_factory=dict)
    ast_inspection_count: int = 0
    ast_to_view_ratio: float = 0.0
    targeted_inspection_ratio: float = 0.0
    models_used: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    inspection_loops: list[str] = field(default_factory=list)

    # Churn, Thrashing & Ratio Metrics
    lines_added: int = 0
    lines_deleted: int = 0
    net_lines_changed: int = 0
    modified_files_count: int = 0
    inspected_lines_count: int = 0
    read_to_write_ratio: float = 0.0
    effort_to_churn_ratio: float = 0.0
    re_edited_files_count: int = 0
    failed_edits_count: int = 0

    # Codebase Size Metrics
    codebase_size: dict[str, Any] = field(default_factory=dict)

    # Phase-Aware Active Duration & Native Token Telemetry (Phase 2: F-TOOL-DASH-006)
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
