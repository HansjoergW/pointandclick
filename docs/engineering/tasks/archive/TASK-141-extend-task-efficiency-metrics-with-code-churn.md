---
id: TASK-141
title: Extend Task Efficiency Audit with Code Churn, Rework Thrashing, and Efficiency Ratios
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: Enhance the analyze-task-efficiency skill and script with code-churn (lines added/deleted, net change), read-to-write ratio, effort-to-churn ratio, file re-edit thrashing, and edit failure diagnostics.
tags: [task, efficiency, tooling, analyze-task-efficiency, metrics, code-churn]
conversation_id: "43d205b4-676e-4e54-939c-2e3ed9b479b1"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-141: Extend Task Efficiency Audit with Code Churn, Rework Thrashing, and Efficiency Ratios

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Agent Efficiency)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `43d205b4-676e-4e54-939c-2e3ed9b479b1`
  - **Design & Thought Log:** [TASK-141-thoughts.md](../../../scratch/TASK-141-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-141-logs.zip](./TASK-141-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
The current `analyze-task-efficiency` skill measures process effort (tool counts, orientation tool calls before first edit, index consultations, AST usage) but lacks visibility into output volume and modification precision. In addition, the monolithic script `analyze_task_efficiency.py` has grown to 735 lines, creating cognitive overhead and maintenance friction.

This task has two major objectives:
1. **Modular Refactoring:** Decompose the 735-line monolithic script into clean, cohesive submodules within `.agents/skills/analyze-task-efficiency/scripts/` (e.g., `models.py`, `log_parser.py`, `formatters.py`, and a slim `analyze_task_efficiency.py` CLI orchestrator), keeping each module well below 300 lines.
2. **New Churn, Thrashing & Ratio Metrics:**
   - **Code Churn & Output Volume:** Lines added, lines deleted, net line change, and modified files count derived from file-editing tools (`replace_file_content`, `multi_replace_file_content`, `write_to_file`).
   - **Context-to-Impact Ratios:**
     - `Read-to-Write Ratio`: Total lines inspected (`view_file` line slices) divided by total lines modified (added + deleted).
     - `Effort-to-Churn Ratio`: Total tool calls per 100 modified lines.
   - **Edit Precision & Thrashing (Rework):** Count of repeated non-contiguous edits per file (re-edit count) and count of failed edit tool executions (e.g. `TargetContent` mismatch).
3. **Markdown, CLI & JSON Reporting:** Updated terminal summaries, markdown reports, and JSON exports to surface these metrics with actionable recommendations.
4. **Comprehensive Test Suite & Documentation:** Add targeted unit tests for all new metrics, churn parsing edge cases (division by zero, corrupted edits), and update the skill documentation.

### 2. Functional & Technical Acceptance Criteria
- [ ] Criterion 1: **Modular Architecture**: The script is decomposed into cohesive modules under `.agents/skills/analyze-task-efficiency/scripts/` (e.g. `models.py`, `formatters.py`, `log_parser.py`, `analyze_task_efficiency.py`), with each individual file strictly below 350 lines. The CLI invocation `python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py ...` remains 100% backwards-compatible.
- [ ] Criterion 2: `TaskEfficiencyReport` dataclass includes `lines_added: int`, `lines_deleted: int`, `net_lines_changed: int`, `modified_files_count: int`, `read_to_write_ratio: float`, `effort_to_churn_ratio: float`, `re_edited_files_count: int`, and `failed_edits_count: int`.
- [ ] Criterion 3: Parser correctly calculates added and deleted lines from `replace_file_content` (`TargetContent` vs `ReplacementContent`), `multi_replace_file_content` (`ReplacementChunks`), and `write_to_file` (`CodeContent` line counts for new/overwritten files).
- [ ] Criterion 4: Parser estimates inspected lines from `view_file` arguments (`EndLine - StartLine + 1`, or default fallback when unspecified) to calculate `read_to_write_ratio`.
- [ ] Criterion 5: Analyzer tracks re-edit thrashing when a file is modified across multiple distinct agent turns.
- [ ] Criterion 6: CLI and Markdown output formats include a dedicated **"Code Churn & Precision"** section with clear tables.
- [ ] Criterion 7: `--json` export outputs all new metrics cleanly.
- [ ] Criterion 8: Comprehensive unit test suite in `tests/skills/test_analyze_task_efficiency.py` and `tests/skills/test_analyze_task_efficiency_churn.py` covers:
  - Line counting for `replace_file_content`, `multi_replace_file_content`, and `write_to_file`.
  - Zero-churn safety (no division-by-zero errors when lines_added + lines_deleted == 0).
  - Accurate calculation of `read_to_write_ratio` and `effort_to_churn_ratio`.
  - File re-edit thrashing detection and failed edit counts.
  - Formatter output verification for CLI, Markdown, and JSON modes.
  - Regression testing ensuring all 9 pre-existing test cases continue to pass.
- [ ] Criterion 9: Update `.agents/skills/analyze-task-efficiency/SKILL.md` to document the new metrics and interpretation guidelines.
- [ ] Criterion 10: **Codebase Size Metrics (Snapshot & Git History)**: Collect Python module count, total LOC, and average lines per module for `src/` and `tests/functional/`. For archived tasks, resolve code size from git history at the task's archiving commit.
- [ ] Criterion 11: **Persistent Metrics Table & Cache**: Maintain `docs/engineering/reports/task_efficiency_index.json` (machine-readable incremental cache) and render `docs/engineering/reports/task_efficiency_table.md` (sortable Markdown table). Support incremental sync so completed tasks are not re-parsed unless requested with `--force`.
- [ ] Criterion 12: **Finalize-Skill Automation**: `.agents/skills/finalize-task/scripts/finalize_task.py` automatically generates the efficiency snapshot upon task completion, appends/updates the entry in the persistent index and table, and includes the updated report files in the task's archiving commit.
- [ ] Criterion 13: **Chronological Metadata & Title Tracking**: Store `task_title`, `commit_hash`, and `commit_timestamp` in `task_efficiency_index.json`. Render `task_efficiency_table.md` with columns for Date, Task Title, and Commit, sorted chronologically (latest completion date first).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Module Boundaries:**
  - `models.py` (`.agents/skills/analyze-task-efficiency/scripts/models.py`):
    - `FileInspectionStat`, `TaskEfficiencyReport`, `CodebaseSizeMetrics` dataclasses.
  - `log_parser.py` (`.agents/skills/analyze-task-efficiency/scripts/log_parser.py`):
    - `TranscriptAnalyzer`: Archive reading, transcript line loop, tool classification, churn counting (`_count_edit_churn`, `_estimate_inspected_lines`), loop detection, and model tracking.
  - `formatters.py` (`.agents/skills/analyze-task-efficiency/scripts/formatters.py`):
    - `format_report_markdown`, terminal table rendering, JSON serialization helper, and table generator for `task_efficiency_table.md`.
  - `codebase_metrics.py` (`.agents/skills/analyze-task-efficiency/scripts/codebase_metrics.py`):
    - Measures Python file counts and line counts in `src/` and `tests/functional/` for current working tree or historical git commit.
  - `table_manager.py` (`.agents/skills/analyze-task-efficiency/scripts/table_manager.py`):
    - Manages incremental sync of `docs/engineering/reports/task_efficiency_index.json` and updates `docs/engineering/reports/task_efficiency_table.md` with chronological sorting.
  - `analyze_task_efficiency.py` (`.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`):
    - CLI entrypoint (`main`, argument parsing, batch handling, file output writing, `--sync-table` flag).
  - Finalize Script: `.agents/skills/finalize-task/scripts/finalize_task.py`
  - Skill Documentation: `.agents/skills/analyze-task-efficiency/SKILL.md` and `.agents/skills/finalize-task/SKILL.md`
  - Tests: `tests/skills/test_analyze_task_efficiency.py`, `tests/skills/test_analyze_task_efficiency_churn.py`, and `tests/skills/test_table_manager.py`
- **Work Packages:**
  - `WP1: Modular Decomposition & Refactoring` *(COMPLETED)*:
    - Extract `models.py` and `formatters.py` from `analyze_task_efficiency.py`.
    - Ensure existing 9 unit tests pass without behavior changes.
  - `WP2: Churn & Precision Extraction Logic` *(COMPLETED)*:
    - Implement churn metrics extraction (`lines_added`, `lines_deleted`, `net_lines_changed`, `modified_files_count`).
    - Implement `read_to_write_ratio`, `effort_to_churn_ratio`, `re_edited_files_count`, and `failed_edits_count` with safe zero handling.
    - Wire into `TaskEfficiencyReport`.
  - `WP3: Heuristic Recommendations & Reporting` *(COMPLETED)*:
    - Add threshold checks for high Read-to-Write ratio (>20:1) and frequent file re-editing (thrashing).
    - Format markdown table and terminal display with clear sections.
    - Ensure `--json` output serializes all fields.
  - `WP4: Test Suite & Documentation Gate` *(COMPLETED)*:
    - Add unit tests for all new metrics and edge cases in `tests/skills/test_analyze_task_efficiency.py` and `test_analyze_task_efficiency_churn.py`.
    - Update `.agents/skills/analyze-task-efficiency/SKILL.md`.
    - Run targeted tests and verify `poetry run python run_qa.py`.
  - `WP5: Codebase Size Metrics (Snapshot & Git History)` *(COMPLETED)*:
    - Create `codebase_metrics.py` to count Python files, total LOC, and average lines/module in `src/` and `tests/functional/`.
    - Support historical commit inspection via `git ls-tree` / `git archive` for archived tasks.
  - `WP6: Persistent Metrics Table & Incremental Cache` *(COMPLETED)*:
    - Create `table_manager.py` maintaining `task_efficiency_index.json` and rendering `task_efficiency_table.md`.
    - Add CLI options `--sync-table` and `--force` to `analyze_task_efficiency.py`.
  - `WP7: Finalize-Task Skill Automation` *(COMPLETED)*:
    - Wire metric snapshot and table updating directly into `finalize_task.py`.
    - Add unit tests validating automatic update on finalization.
  - `WP8: Chronological Commit & Title Metadata Tracking`:
    - Extract `task_title`, `commit_hash`, and `commit_timestamp` in `TableManager`.
    - Sort `task_efficiency_table.md` chronologically by completion timestamp descending.
    - Display Date, Title, and Commit Hash in the overview table.

## II. HOW (Implementation Details & Real-Time Log)

### 1. Source Code Modifications
- **`.agents/skills/analyze-task-efficiency/scripts/models.py`:**
  - Extracted dataclasses from monolithic script into clean models module (45 lines).
  - Extended `TaskEfficiencyReport` with `lines_added`, `lines_deleted`, `net_lines_changed`, `modified_files_count`, `inspected_lines_count`, `read_to_write_ratio`, `effort_to_churn_ratio`, `re_edited_files_count`, and `failed_edits_count`.
- **`.agents/skills/analyze-task-efficiency/scripts/log_parser.py`:**
  - Implemented `_extract_edit_churn` parsing added/deleted lines for `replace_file_content` (`TargetContent` vs `ReplacementContent`), `multi_replace_file_content` (`ReplacementChunks`), and `write_to_file`.
  - Implemented `_estimate_viewed_lines` calculating `EndLine - StartLine + 1` from `view_file`.
  - Implemented multi-turn re-edit tracking (`file_edit_turns` per file across planner turns) to capture edit thrashing.
  - Implemented failed edit counting (`status == 'ERROR'` or tool error response detection).
  - Maintained zero-division protection returning `0.0` for all ratio metrics when total churn is zero.
  - Added threshold recommendations for high Read-to-Write ratio (>25:1), frequent re-edits (>=3 files), and failed edits (>=2).
- **`.agents/skills/analyze-task-efficiency/scripts/formatters.py`:**
  - Extracted reporting utilities into dedicated formatters module (175 lines).
  - Added `_format_churn_and_precision_section` rendering lines added/deleted, read-to-write ratio, effort-to-churn ratio, re-edit thrashing, and failed edits.
  - Added `format_report_json` serializing all new metrics into machine-readable JSON.
- **`.agents/skills/analyze-task-efficiency/scripts/codebase_metrics.py` (WP5):**
  - Implemented `measure_working_tree_codebase` counting Python modules, total LOC, and average LOC/module in `src/` and `tests/functional/`.
  - Implemented `measure_git_commit_codebase` using in-memory `git archive` streaming for fast LOC resolution at historical git commits.
- **`.agents/skills/analyze-task-efficiency/scripts/table_manager.py` (WP6):**
  - Implemented `TableManager` maintaining `docs/engineering/reports/task_efficiency_index.json` as an incremental JSON cache.
  - Implemented Markdown table renderer generating `docs/engineering/reports/task_efficiency_table.md` with standard YAML frontmatter.
  - Added CLI flag `--sync-table` to `analyze_task_efficiency.py` (synced 113 historical tasks).
- **`.agents/skills/finalize-task/scripts/finalize_task.py` & `SKILL.md` (WP7):**
  - Integrated automated efficiency recording upon task finalization: parses logs archive, records snapshot in `task_efficiency_index.json` and updates `task_efficiency_table.md`.
  - Added report files to atomic archive commit.

### 2. Test Code Modifications
- **`tests/skills/test_analyze_task_efficiency.py`:**
  - Verified 9 pre-existing tests pass with zero regressions.
- **`tests/skills/test_analyze_task_efficiency_churn.py`:**
  - Added tests for line-accurate churn calculation, multi-chunk replaces, file writes, re-edit thrashing, inspected lines estimation, and ratio calculations.
  - Added tests for zero-division safety and failed edit counts.
- **`tests/skills/test_table_manager.py`:**
  - Added unit tests for `measure_working_tree_codebase` and `TableManager` index writing / Markdown rendering.

---

## III. QA (Quality Gate & Verification)

### 1. Verification Summary
- **Targeted Test Execution:**
  - `poetry run pytest tests/skills/`: 24 passed in 3.23s.
  - `poetry run pytest tests/compliance/code/test_test_module_size.py`: 1 passed (all test modules <= 400 lines).
  - `poetry run pytest tests/compliance/document/test_docs_frontmatter_compliance.py`: 1 passed.
- **Full QA Gate:**
  - `poetry run python run_qa.py`: 100% Pass (0 failures, 68.33s).

```text
========================================================================
  Point & Click Adventure – FULL QA CHECK
========================================================================
  SUMMARY (68.33s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

### 2. Manual CLI Verification
- Tested `python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --recent 1`: Verified Markdown rendering with Code Churn & Precision.
- Tested `python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table`: Synced 113 historical tasks into [task_efficiency_table.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_table.md) and [task_efficiency_index.json](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_index.json). Incremental sync took < 0.2s for 0 pending tasks.
