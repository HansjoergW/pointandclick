---
id: TASK-124
title: Track Central Skill and Efficiency Script Usage in Task Efficiency Audit
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Extend analyze-task-efficiency skill and CLI to measure the invocation and utilization of central efficiency skills and helper scripts (such as inspect_ast, refactor_symbol, update_code_index).
tags: [task, analyze-task-efficiency, metrics, skill-usage, ast-inspection, audit]
conversation_id: "8fba8f33-a920-494b-b3ef-d3cdef503719"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-124: Track Central Skill and Efficiency Script Usage in Task Efficiency Audit

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
  - Preceding Tasks:
    - [docs/engineering/tasks/archive/TASK-114-implement-analyze-task-efficiency-skill.md](../../../engineering/tasks/archive/TASK-114-implement-analyze-task-efficiency-skill.md)
    - [docs/engineering/tasks/archive/TASK-123-implement-ast-code-inspector-tool-and-skill.md](../../../engineering/tasks/archive/TASK-123-implement-ast-code-inspector-tool-and-skill.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `f843e116-f4e1-4beb-98fb-42885bc2dfb9`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-124-logs.zip](./TASK-124-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production and script code must not use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims.
- 🛠️ **Canonical Attribute Access:** Objects and models must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use AST Refactoring tooling for renaming classes, methods, or modules.
- 🔒 **Zero Positional Arguments Policy:** Public methods, functions, and CLI functions must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `analyze-task-efficiency` audits conversation transcripts for basic tool calls (`view_file`, `replace_file_content`, `run_command`), index inspections (`code_index.json`, `test_index.json`), and model selections. However, it does not detect whether an agent actively utilized **Token-Efficiency Tools** (specialized skills and scripts designed to avoid monolithic file inspection and high token consumption).

Without measuring the adoption rate of these specialized tools, developers cannot verify whether agents adhere to the ASE directive to prefer targeted AST queries and index lookups over full `view_file` calls.

This task extends `analyze_task_efficiency.py` and `.agents/skills/analyze-task-efficiency/SKILL.md` to:
1. Detect and track **Token-Efficiency Skills**:
   - `inspect-ast` (`.agents/skills/inspect-ast/`)
   - `refactor-symbol` (`.agents/skills/refactor-symbol/`)
   - `query-task-history` (`.agents/skills/query-task-history/`)
   - (Plus generic capture of any other skill lookups under `.agents/skills/<skill-name>/`).
2. Detect and track **Token-Efficiency Scripts** invoked via `run_command`:
   - `inspect_ast.py` (AST/Rope symbol inspector; location-agnostic: matches `scripts/inspect_ast.py` or `.agents/skills/.../inspect_ast.py`)
   - `refactor_symbol.py` (AST symbol renamer; location-agnostic)
   - `update_code_index.py` & `update_test_index.py` (Architecture and test index synchronizers)
3. Calculate explicit **Token-Efficiency Ratios**:
   - **AST-to-View Ratio:**
     $$\text{ast\_to\_view\_ratio} = \frac{\text{inspect\_ast Aufrufe}}{\text{view\_file Aufrufe}}$$
   - **Targeted Inspection Ratio:**
     $$\text{targeted\_ratio} = \frac{\text{inspect\_ast Aufrufe} + \text{Index Lookups}}{\text{view\_file Aufrufe}}$$
4. Present these metrics clearly in terminal CLI output, Markdown summary reports, and JSON output formats.

### 2. Functional & Technical Acceptance Criteria

#### WP 1: Metric Tracking & Model Extensions
- [x] **Data Model Updates:**
  - Extend `TaskEfficiencyReport` in `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` with:
    - `skill_consultations: dict[str, int]` (mapping skill name -> number of times its `SKILL.md` or directory was viewed/referenced).
    - `efficiency_script_invocations: dict[str, int]` (mapping efficiency script -> execution count in `run_command`: `inspect_ast.py`, `refactor_symbol.py`, `update_code_index.py`, `update_test_index.py`).
    - `ast_inspection_count: int` (number of times `inspect_ast.py` was executed).
    - `ast_to_view_ratio: float` (ratio of `ast_inspection_count` to total `view_file` calls, 0.0 if view_file == 0).
    - `targeted_inspection_ratio: float` (ratio of `(ast_inspection_count + index_inspections)` to total `view_file` calls, 0.0 if view_file == 0).
- [x] **Transcript Extraction Logic:**
  - Parse `tool_calls` for `view_file` targeting `.agents/skills/(?P<skill>[^/\\]+)`.
  - Parse `tool_calls` for `run_command` matching efficiency scripts using location-agnostic patterns (e.g. `(?:\b|/|\\)inspect_ast\.py\b`, `(?:\b|/|\\)refactor_symbol\.py\b`, `(?:\b|/|\\)update_code_index\.py\b`, `(?:\b|/|\\)update_test_index\.py\b`).

#### WP 2: Report Formatting & Skill Documentation
- [x] **CLI & Report Output:**
  - Update `format_markdown_report` and terminal text output in `analyze_task_efficiency.py` to include a dedicated section:
    - `### Token Efficiency & Tooling Adoption` listing:
      - Consulted Token-Efficiency Skills (`inspect-ast`, `refactor-symbol`, `query-task-history`, and any other skills).
      - Efficiency Script Invocations (`inspect_ast.py`, `refactor_symbol.py`, index updates).
      - Key Ratios: `AST-to-View Ratio` and `Targeted Inspection Ratio` with evaluation indicators.
  - Ensure `--json` output serializes the new fields deterministically.
- [x] **Skill Update:**
  - Update `.agents/skills/analyze-task-efficiency/SKILL.md` documenting the new metric definitions and interpretation benchmarks.

#### WP 3: Functional Tests & QA Gate
- [x] **Test Coverage:**
  - Add unit/functional tests in `tests/skills/test_analyze_task_efficiency.py` verifying transcript parsing of skill inspections and script runs (both under `scripts/` and under `.agents/skills/`).
- [x] **QA Gate:**
  - `poetry run python run_qa.py` passes with zero lint, format, typecheck, or test failures.

### 3. Architecture & Design Freeze
- **Data Model Extensions (`TaskEfficiencyReport`):**
  ```python
  skill_consultations: dict[str, int] = field(default_factory=dict)
  efficiency_script_invocations: dict[str, int] = field(default_factory=dict)
  ast_inspection_count: int = 0
  ast_to_view_ratio: float = 0.0
  targeted_inspection_ratio: float = 0.0
  ```
- **Parsing Rules:**
  - `view_file`: Match path containing `.agents/skills/(?P<skill>[^/\\.]+)/` to extract `<skill>`.
  - `run_command`: Match command line against location-agnostic regexes:
    - `inspect_ast.py`: `re.compile(r"(?:\b|[/\\])inspect_ast\.py\b")`
    - `refactor_symbol.py`: `re.compile(r"(?:\b|[/\\])refactor_symbol\.py\b")`
    - `update_code_index.py`: `re.compile(r"(?:\b|[/\\])update_code_index\.py\b")`
    - `update_test_index.py`: `re.compile(r"(?:\b|[/\\])update_test_index\.py\b")`
- **Ratio Calculation:**
  - If `total_view_files == 0`: ratios are `0.0`.
  - Otherwise rounded to 2 decimal places:
    $$\text{ast\_to\_view\_ratio} = \text{round}\left(\frac{\text{ast\_inspection\_count}}{\text{total\_view\_files}}, 2\right)$$
    $$\text{targeted\_ratio} = \text{round}\left(\frac{\text{ast\_inspection\_count} + \text{code\_index\_inspections} + \text{test\_index\_inspections}}{\text{total\_view\_files}}, 2\right)$$
- **Layer & Clean Architecture Compliance:**
  - Tool lives in `.agents/skills/analyze-task-efficiency/scripts/` (developer tooling outside `src/pacframework/`).
  - No dependencies on framework engine code. Zero external dependencies beyond standard library (`dataclasses`, `re`, `json`, `pathlib`, `collections`).
  - Functional tests in `tests/skills/test_analyze_task_efficiency.py`.

---

## II. HOW (Architecture & Implementation Plan)

### 1. Architectural Concept
- Enhanced `TranscriptAnalyzer` in `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` to extract command invocations from `run_command` arguments and skill path lookups from `view_file` arguments during line iteration.
- Decomposed `_compute_report` into `_parse_transcript_lines` and `format_report_markdown` into `format_single_task_markdown` and `_format_token_efficiency_section` to maintain low cognitive complexity and comply with Ruff metrics.
- Updated `format_report_markdown`, terminal printing, and recommendation engine for token efficiency ratios.
- Updated `.agents/skills/analyze-task-efficiency/SKILL.md` with guidelines on interpreting token efficiency metrics.

### 2. File Artifacts & Changes
- `[MODIFY] .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` - Added tracking for skills, scripts, and AST / targeted ratios.
- `[MODIFY] .agents/skills/analyze-task-efficiency/SKILL.md` - Documented new metrics and report section.
- `[MODIFY] tests/skills/test_analyze_task_efficiency.py` - Added comprehensive test cases for skill/script audit and location-agnostic execution.

### 3. Execution Log / Notes
- Enhanced `test_main_cli_execution` and added `test_token_efficiency_script_location_agnostic` to cover scripts executed from `.agents/skills/`, `scripts/`, or via Windows backslashes.
- Verified live analysis against archived task `TASK-123` via CLI (`ast_to_view_ratio: 0.53`, `targeted_inspection_ratio: 0.57`).

---

## III. QA (Verification & Quality Gate)

### 1. Targeted Test Commands
- `poetry run pytest tests/skills/test_analyze_task_efficiency.py` -> 7 passed in 0.22s.
- `poetry run ruff check .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py tests/skills/test_analyze_task_efficiency.py` -> All checks passed!
- `poetry run pyright .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py tests/skills/test_analyze_task_efficiency.py` -> 0 errors, 0 warnings.

### 2. Full QA Gate Execution
`poetry run python run_qa.py` passed with code 0:
```
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```
