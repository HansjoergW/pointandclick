---
id: TASK-316
title: Decompose TranscriptAnalyzer and Fix Batched edit_file Churn Counting
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-316: Decompose TranscriptAnalyzer and Fix Batched edit_file Churn Counting."
tags: [task, harness_optimization]
---

# TASK-316: Decompose TranscriptAnalyzer and Fix Batched edit_file Churn Counting

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Trigger Retrospective: [TASK-315](../archive/TASK-315-optimize-walkbox-visibility-graph-pathfinding-and-clamp-update-delta-time.md)
  - Active Guidelines: [architecture.md](../../guidelines/architecture.md), [code.md](../../guidelines/code.md) (`CDE-PYT-018`), [tests.md](../../guidelines/tests.md) (`CDE-TST-011`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `8a3cf584-89b9-41cf-8d33-d589fdd49339`
  - **Implementation Conversation ID:** `8a3cf584-89b9-41cf-8d33-d589fdd49339`
  - **Retrospective Conversation ID:** `8a3cf584-89b9-41cf-8d33-d589fdd49339`
  - **Design & Thought Log:** [TASK-316-thoughts.md](../../../scratch/TASK-316-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-316-preparation-logs.zip](./TASK-316-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-316-logs.zip](./TASK-316-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-316-retro-logs.zip](./TASK-316-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Fix inaccurate code-churn and read-to-write ratio reporting for V2 batched `edit_file(..., Edits=[...])` calls while cleanly decomposing the monolithic `tools/task_efficiency/parsers/transcript.py` (~869 LOC, with a brittle 27-element positional tuple return) into cohesive, single-responsibility parser submodules under `tools/task_efficiency/parsers/`.

### 2. Functional & Technical Acceptance Criteria
- [x] `extract_edit_churn` accurately sums added and deleted lines across all `{"Target": ..., "Replacement": ...}` entries when `edit_file` is invoked with a batched `Edits` list, while preserving exact behavior for single `Target`/`Replacement` `edit_file`, `write_file`, `replace_file_content`, and `multi_replace_file_content` calls.
- [x] `tools/task_efficiency/parsers/transcript.py` is decomposed into cohesive submodules (`tool_extractors.py`, `event_stream.py`, `transcript.py`), each staying cleanly in the green zone (`<= 400` LOC).
- [x] The 27-element positional tuple returned by `_parse_transcript_lines` is replaced by a strongly-typed `TranscriptParseMetrics` dataclass with an explicit `merge_phase_metrics` helper.
- [x] All existing `tests/tools/task_efficiency/` suites pass with zero regressions, plus new unit tests cover batched `edit_file(..., Edits=[...])`, mixed single/batched edits, empty/malformed `Edits` entries, and `TranscriptParseMetrics` phase merging.
- [x] Re-analyzing archived V2 tasks (such as `TASK-315`) produces accurate `Line Churn` and `Read-to-Write Ratio` reflecting batched `edit_file` edits.
- [x] Historical efficiency records, Markdown table (`task_efficiency_table.md`), and interactive dashboard (`task_efficiency_dashboard.html`) are recalculated and resynchronized via `poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table --force`.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-315` retrospective revealed `analyze_task_efficiency.py` under-counted churn (`+22/-5` instead of actual multi-edit churn) because `edit_file` only read top-level `Target`/`Replacement` and ignored batched `Edits=[...]`. At the same time, `transcript.py` has grown to 869 LOC (exceeding the 800-LOC hard ceiling) and passes a fragile 27-element positional tuple between `_parse_transcript_lines` and `_compute_report`.
- **Affected Skills / Scripts / Rules:** `.agents/skills/analyze-task-efficiency/`, `tools/task_efficiency/parsers/`.

- **Data Model Changes:**
  - Introduce `TranscriptParseMetrics` dataclass in `tools/task_efficiency/parsers/event_stream.py` replacing the 27-element positional tuple.
- **Interface & API Changes:**
  - `tools/task_efficiency/parsers/tool_extractors.py` (NEW):
    - `clean_arg_value(*, value: Any) -> str`
    - `is_source_or_test_file(*, path: str) -> bool`
    - `extract_target_file(*, call_args: dict[str, Any]) -> str`
    - `count_lines_in_text(*, text: str) -> int`
    - `extract_edit_churn(*, call_name: str, call_args: dict[str, Any]) -> tuple[int, int]` (for `edit_file`: when `Edits` is a non-empty list, sums added/deleted lines across all valid dict entries; otherwise falls back to top-level `Target`/`Replacement`)
    - `estimate_viewed_lines(*, call_args: dict[str, Any]) -> int`
  - `tools/task_efficiency/parsers/event_stream.py` (NEW):
    - `TranscriptParseMetrics` dataclass
    - `parse_transcript_lines(*, content: str, is_prep_file: bool, start_in_impl: bool) -> TranscriptParseMetrics`
    - `merge_phase_metrics(*, prep: TranscriptParseMetrics, impl: TranscriptParseMetrics) -> TranscriptParseMetrics`
  - `tools/task_efficiency/parsers/transcript.py` (REFACTORED):
    - Retains `TranscriptAnalyzer` facade (`analyze`, `_compute_report`, zip reading) delegating extraction and stream parsing to `tool_extractors.py` and `event_stream.py`.
    - Re-exports `clean_arg_value`, `is_source_or_test_file`, `extract_target_file` for full caller compatibility.
- **Design Decisions & Patterns:**
  - Pure stateless extraction functions (`tool_extractors.py`) + typed intermediate value/state object (`TranscriptParseMetrics` in `event_stream.py`) + thin orchestrator facade (`TranscriptAnalyzer` in `transcript.py`).
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Extract `tool_extractors.py` & Implement Batched `edit_file` Churn Extraction**
    - Source: `tools/task_efficiency/parsers/tool_extractors.py` (NEW), `tools/task_efficiency/parsers/transcript.py`
    - Tests: `tests/tools/task_efficiency/test_v2_format.py`, `tests/tools/task_efficiency/test_churn.py`
    - Gate: `poetry run pytest tests/tools/task_efficiency/ -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Extract `event_stream.py` with Typed `TranscriptParseMetrics` & Slim `transcript.py`**
    - Source: `tools/task_efficiency/parsers/event_stream.py` (NEW), `tools/task_efficiency/parsers/transcript.py`, `tools/task_efficiency/parsers/__init__.py`
    - Tests: `tests/tools/task_efficiency/test_parsers.py`, `tests/tools/task_efficiency/test_phases.py`, `tests/tools/task_efficiency/test_scoped_edits.py`
    - Gate: `poetry run pytest tests/tools/task_efficiency/ -v` + `poetry run python run_qa.py --preflight` + recalculate historical efficiency data via `poetry run python .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py --sync-table --force` -> `git commit`
  - [x] **WP3: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only `research` subagent audit (`HRN-TSK-001`) + `poetry run python run_qa.py` -> final atomic commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_efficiency/parsers/transcript.py` | Source | 869 | -570 | Split into `tool_extractors.py` + `event_stream.py` (~300 LOC final) |
  | `tools/task_efficiency/parsers/tool_extractors.py` | Source (NEW) | 0 | +180 | Green zone (~180 LOC) |
  | `tools/task_efficiency/parsers/event_stream.py` | Source (NEW) | 0 | +380 | Green zone (~380 LOC) |
  | `tools/task_efficiency/parsers/__init__.py` | Source | 15 | +10 | Keep (~25 LOC, green zone) |
  | `tests/tools/task_efficiency/test_v2_format.py` | Test | 191 | +60 | Keep (~251 LOC, green zone) |
  | `tests/tools/task_efficiency/test_churn.py` | Test | 213 | +40 | Keep (~253 LOC, green zone) |
  | `tests/tools/task_efficiency/test_parsers.py` | Test | 368 | +30 | Keep (~398 LOC, green zone) |
  | `tests/tools/task_efficiency/test_phases.py` | Test | 184 | +0 | Regression verification (~184 LOC, green zone) |
  | `tests/tools/task_efficiency/test_scoped_edits.py` | Test | 200 | +0 | Regression verification (~200 LOC, green zone) |
- **ADR Reference:** None (internal tooling parser decomposition).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/code.md).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Tool Extractors (`WP1`)**
  - [NEW] [tool_extractors.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/tool_extractors.py) — Extracted stateless helpers (`clean_arg_value`, `is_source_or_test_file`, `extract_target_file`, `count_lines_in_text`, `extract_edit_churn`, `estimate_viewed_lines`) and added batched `edit_file(Edits=[...])` churn support (native list and JSON-stringified compact payloads).
  - [MODIFY] [transcript.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/transcript.py) — Delegated extraction helpers to `tool_extractors.py` while re-exporting compatibility helpers.
- [x] **Component: Event Stream & Typed Metrics (`WP2`)**
  - [NEW] [event_stream.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/event_stream.py) — Introduced `TranscriptParseMetrics` dataclass, `parse_transcript_lines`, and `merge_phase_metrics` replacing the 27-element positional tuple.
  - [MODIFY] [transcript.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/transcript.py) — Slimmed to thin `TranscriptAnalyzer` facade (250 LOC) and preferred untruncated `transcript_full.jsonl` when present in archive zips.
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/__init__.py) — Exported `TranscriptParseMetrics`, `parse_transcript_lines`, `merge_phase_metrics`, and tool extractors.
  - [MODIFY] [task_efficiency_table.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_table.md) & [task_efficiency_dashboard.html](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/task_efficiency_dashboard.html) — Resynchronized 334 historical task efficiency records via `--sync-table --force`.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests (`WP1` & `WP2`)**
  - [MODIFY] [test_v2_format.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_v2_format.py) — Added `test_v2_batched_edit_file_and_mixed_churn` and `test_v2_prefers_transcript_full_jsonl_over_truncated_compact_transcript`.
  - [MODIFY] [test_churn.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_churn.py) — Added `test_extract_edit_churn_batched_and_malformed_edits` (including JSON-stringified and truncated `Edits`).
  - [MODIFY] [test_parsers.py](file:///c:/ieu/projects/pointAndClick/tests/tools/task_efficiency/test_parsers.py) — Added `test_merge_phase_metrics_combines_prep_and_impl_counters`.

### 3. Execution Log / Notes
- **WP1 Completed:** Extracted `tools/task_efficiency/parsers/tool_extractors.py` (156 LOC), implemented batched `edit_file(Edits=[...])` churn summation with malformed/empty entry resilience, delegated from `transcript.py`, and added unit tests in `test_v2_format.py` and `test_churn.py`. Verified via `poetry run pytest tests/tools/task_efficiency/ -v` (61 passed) and `poetry run python run_qa.py --preflight` (all PASS).
- **WP2 Completed:** Extracted `tools/task_efficiency/parsers/event_stream.py` with typed `TranscriptParseMetrics`, `parse_transcript_lines`, and `merge_phase_metrics`, slimming `transcript.py` to 250 LOC. Real-world verification against `TASK-315-logs.zip` uncovered that compact `transcript.jsonl` serializes `edit_file.Edits` as a JSON string truncated at 2048 chars while `transcript_full.jsonl` stores the full native `list`; updated `_extract_batched_entries_churn` to also parse JSON strings and `_read_transcript_from_zip` to prefer `transcript_full.jsonl`. `TASK-315` now reports accurate churn (`+1003/-479`, `0.8:1` read-to-write ratio vs. previous `+22/-5`, `44.7:1`). Verified via `poetry run pytest tests/tools/task_efficiency/ -q` (63 passed), `run_qa.py --preflight` (all PASS), and `--sync-table --force` (334 tasks resynchronized).
- **WP3 Independent Subagent Audit (`HRN-TSK-001`):** Fresh read-only `research` subagent (`53c98741-3360-4694-b583-86762bf6d29d`) audited all changed files against Section I (`WHAT`) and engineering guidelines. Initial verdict `DEFECTS_FOUND` flagged 7 Ruff complexity/nesting violations in `event_stream.py` (since `run_qa.py` only lints `src/ tests/`) and a minor edge case where JSON-stringified `"[]"` did not fall back to top-level `Target`/`Replacement`. Both resolved: extracted `_StreamTracker`, `_record_mcp_call`, `_record_step_header`, and `_handle_tool_effects` in `event_stream.py` (397 LOC, 0 Ruff errors), moved `EDIT_TOOLS`/`VIEW_TOOLS`/`AST_MCP_TOOLS` to `tool_extractors.py` (216 LOC), added `_parse_batched_entries` for `"[]"` fallback + unit test in `test_churn.py`. Re-verified: `ruff check` & `ruff format --check` 0 errors across all modified files, all 3 parser modules `<= 400` LOC (`tool_extractors.py`: 216, `event_stream.py`: 397, `transcript.py`: 250), and `pytest tests/tools/task_efficiency/` 63/63 passed.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `tools/task_efficiency` suite -> `poetry run pytest tests/tools/task_efficiency/ -q` (63 passed)
- [x] **Static Code Analysis (Linting/Formatting):** Full QA gate + Ruff on `tools/task_efficiency/parsers/` -> `poetry run python run_qa.py` (all 15 checks PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (86.74s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.31s)
  [PASS]  Pyright Type Check (Framework) (42.86s)
  [PASS]  ASE Static Compliance Check (45.28s)
  [PASS]  Pytest Functional (Framework) (55.00s)
  [PASS]  Pytest E2E (Scene Designer) (16.33s)
  [PASS]  Pytest E2E (Framework) (13.02s)
  [PASS]  Pytest Tools (46.47s)
  [PASS]  Pytest Repository Scripts (15.89s)
  [PASS]  Pytest Agent Skills (47.57s)
  [PASS]  Ruff Format Check (Demo Game) (0.24s)
  [PASS]  Ruff Lint Check (Demo Game) (0.27s)
  [PASS]  Pyright Type Check (Demo Game) (6.99s)
  [PASS]  Pytest Functional (Demo Game) (15.68s)
  [PASS]  Pytest Compliance (Demo Game) (12.72s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 68 agent steps
- **Phases (Tools & Turns):** Prep: 30 tools (4 user turns) | Impl: 101 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 27 calls (before first code edit) | Prep Orient: 30 calls
- **Total Tool Invocations:** 131
- **Top Tools:** `read_file`: 26 (19.8%), `run_command`: 24 (18.3%), `call_mcp_tool`: 24 (18.3%), `update_focus`: 22 (16.8%), `edit_file`: 22 (16.8%)
- **Code Churn:** +1792 / -365 lines (Net: +1427, Total: 2157 across 9 files)
- **Read-to-Write Ratio:** 0.70 | **AST-to-View Ratio:** 0.92 | **Targeted Inspection Ratio:** 0.96

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `transcript.py` (5 views): `c:/ieu/projects/pointAndClick/tools/task_efficiency/parsers/transcript.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'transcript.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (27 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- When modifying Python modules under `tools/`, run `poetry run ruff check tools/<pkg>/` explicitly in addition to `run_qa.py --preflight`, since `tools/runqa/runner.py` scopes Ruff linting to `src/` and `tests/`.
- Always verify transcript/parser changes against a real archived zip (`analyze_task_efficiency.py --task TASK-XXX`) in addition to synthetic unit fixtures, as compact `transcript.jsonl` truncates and stringifies large tool arguments (`Edits`) whereas `transcript_full.jsonl` preserves native untruncated payloads.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-316-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

