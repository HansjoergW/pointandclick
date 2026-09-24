---
id: TASK-124
title: Track Central Skill and Efficiency Script Usage in Task Efficiency Audit
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Extend analyze-task-efficiency skill and CLI to measure the invocation and utilization of central efficiency skills and helper scripts (such as inspect_ast, refactor_symbol, update_code_index).
tags: [task, analyze-task-efficiency, metrics, skill-usage, ast-inspection, audit]
conversation_id: "f843e116-f4e1-4beb-98fb-42885bc2dfb9"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-124: Track Central Skill and Efficiency Script Usage in Task Efficiency Audit

## metadata
- **Status:** PLANNED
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
- [ ] **Data Model Updates:**
  - Extend `TaskEfficiencyReport` in `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` with:
    - `skill_consultations: dict[str, int]` (mapping skill name -> number of times its `SKILL.md` or directory was viewed/referenced).
    - `efficiency_script_invocations: dict[str, int]` (mapping efficiency script -> execution count in `run_command`: `inspect_ast.py`, `refactor_symbol.py`, `update_code_index.py`, `update_test_index.py`).
    - `ast_inspection_count: int` (number of times `inspect_ast.py` was executed).
    - `ast_to_view_ratio: float` (ratio of `ast_inspection_count` to total `view_file` calls, 0.0 if view_file == 0).
    - `targeted_inspection_ratio: float` (ratio of `(ast_inspection_count + index_inspections)` to total `view_file` calls, 0.0 if view_file == 0).
- [ ] **Transcript Extraction Logic:**
  - Parse `tool_calls` for `view_file` targeting `.agents/skills/(?P<skill>[^/\\]+)`.
  - Parse `tool_calls` for `run_command` matching efficiency scripts using location-agnostic patterns (e.g. `(?:\b|/|\\)inspect_ast\.py\b`, `(?:\b|/|\\)refactor_symbol\.py\b`, `(?:\b|/|\\)update_code_index\.py\b`, `(?:\b|/|\\)update_test_index\.py\b`).

#### WP 2: Report Formatting & Skill Documentation
- [ ] **CLI & Report Output:**
  - Update `format_markdown_report` and terminal text output in `analyze_task_efficiency.py` to include a dedicated section:
    - `### Token Efficiency & Tooling Adoption` listing:
      - Consulted Token-Efficiency Skills (`inspect-ast`, `refactor-symbol`, `query-task-history`, and any other skills).
      - Efficiency Script Invocations (`inspect_ast.py`, `refactor_symbol.py`, index updates).
      - Key Ratios: `AST-to-View Ratio` and `Targeted Inspection Ratio` with evaluation indicators.
  - Ensure `--json` output serializes the new fields deterministically.
- [ ] **Skill Update:**
  - Update `.agents/skills/analyze-task-efficiency/SKILL.md` documenting the new metric definitions and interpretation benchmarks.

#### WP 3: Functional Tests & QA Gate
- [ ] **Test Coverage:**
  - Add unit/functional tests in `tests/skills/test_analyze_task_efficiency.py` verifying transcript parsing of skill inspections and script runs (both under `scripts/` and under `.agents/skills/`).
- [ ] **QA Gate:**
  - `poetry run python run_qa.py` passes with zero lint, format, typecheck, or test failures.

---

## II. HOW (Architecture & Implementation Plan)

### 1. Architectural Concept
- Enhance the regex and AST parser inside `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` to extract command invocations from `run_command` arguments and skill path lookups from `view_file` arguments.
- Keep the script zero-dependency standard-library Python (using `dataclasses`, `re`, `json`, `pathlib`).

### 2. File Artifacts & Changes
- `[MODIFY] .agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` - Add tracking for skills, scripts, and AST ratio.
- `[MODIFY] .agents/skills/analyze-task-efficiency/SKILL.md` - Document new metrics and report section.
- `[MODIFY] tests/skills/test_analyze_task_efficiency.py` - Add test cases for skill/script audit.

---

## III. QA (Verification & Quality Gate)

### 1. Targeted Test Commands
- `poetry run pytest tests/skills/test_analyze_task_efficiency.py`

### 2. Full QA Gate Execution
- `poetry run python run_qa.py`
