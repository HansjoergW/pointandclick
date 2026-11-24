---
id: TASK-271
title: Prioritize Native ast-inspector MCP Tools Over CLI Subprocesses
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-271: Prioritize Native ast-inspector MCP Tools Over CLI Subprocesses."
tags: [task, harness_optimization]
---

# TASK-271: Prioritize Native ast-inspector MCP Tools Over CLI Subprocesses

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [TASK-270 Retrospective](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/archive/TASK-270-fix-wide-scene-parallax-layer-scaling-and-world-bounds-discrepancy.md) (48 `inspect_ast.py` CLI calls vs 0 `ast-inspector` MCP calls)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `325f590c-2575-4eaa-9f1e-ec35e63289d6`
  - **Implementation Conversation ID:** `69fb9b74-2c4d-44b3-af7e-fd2d0b494f33`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-271-thoughts.md](../../../scratch/TASK-271-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-271-preparation-logs.zip](./TASK-271-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-271-logs.zip](./TASK-271-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-271-retro-logs.zip](./TASK-271-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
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
Eliminate repeated Python/Poetry subprocess startup latency from `inspect_ast.py` CLI invocations by making the native `ast-inspector` MCP server (`tools/ast_mcp/`) the primary, zero-friction AST inspection path. Extend `tools/ast_mcp/tools.py` with full CLI parity (`ast_get_map`, `ast_get_modules`, `ast_get_imports`, `ast_get_test_func`) and fix the broken `ast_get_impact` parameter mapping, inline exact `call_mcp_tool` schemas/examples into `.agents/AGENTS.md`, `docs/engineering/tasks/task_template.md`, and `.agents/skills/inspect-ast/SKILL.md`, and add a non-blocking PreToolUse advisory in `scripts/loop_detector.py` nudging CLI `inspect_ast.py` calls toward `ast-inspector` MCP.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Full MCP Tool Parity):** `tools/ast_mcp/server.py` (`tools/list`) exposes all 12 AST inspection tools with valid JSON schemas: existing 8 tools plus `ast_get_map`, `ast_get_modules`, `ast_get_imports`, and `ast_get_test_func`.
- [x] **AC2 (Working Execution & `ast_get_impact` Fix):** Executing each new tool (`ast_get_map`, `ast_get_modules`, `ast_get_imports`, `ast_get_test_func`) and `ast_get_impact` via `execute_ast_tool` / `tools/call` succeeds and returns formatted Markdown matching `inspect_ast.py` output, with controlled `isError: true` responses on missing or invalid arguments.
- [x] **AC3 (MCP-First Agent Directives & Inline Schemas):** `.agents/AGENTS.md`, `docs/engineering/tasks/task_template.md`, `.agents/skills/inspect-ast/SKILL.md`, and `tools/ast_mcp/DEV_README.md` declare `ast-inspector` MCP as the primary AST inspection interface, inline the exact `call_mcp_tool` tool names and argument schemas, and clearly position `inspect_ast.py` CLI as fallback-only.
- [x] **AC4 (Non-Blocking CLI-to-MCP Advisory in `loop_detector.py`):** Invoking `inspect_ast.py` via `run_command` triggers a non-blocking `{"decision": "allow", "reason": "[ADVISORY: PREFER_AST_MCP] ..."}` advisory recommending the equivalent `ast-inspector` MCP tool (while remaining exempt from the exploration budget), and existing `BROAD_VIEW` / `MULTI_VIEW` / `LOOP_PREVENTION_HOOK` hints reference `ast-inspector` MCP instead of `inspect_ast.py`.
- [x] **AC5 (Verification, Audit & Full QA Gate):** Unit tests in `tests/tools/test_ast_mcp_server.py` and `tests/scripts/test_loop_detector.py` verify all new MCP tools, `ast_get_impact`, and hook advisories; an independent read-only `research` subagent audit passes; and `poetry run python run_qa.py` passes with ≥90% coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-270` Retrospective Efficiency Report (48 `inspect_ast.py` CLI subprocess calls vs. 0 `ast-inspector` MCP calls caused by lazy MCP tool schemas, CLI-first wording in `.agents/AGENTS.md` / `task_template.md` / `loop_detector.py`, and missing `map`/`modules`/`imports`/`test-func` MCP tools).
- **Affected Skills / Scripts / Rules:** `tools/ast_mcp/tools.py`, `tools/ast_mcp/DEV_README.md`, `scripts/loop_detector.py`, `.agents/AGENTS.md`, `docs/engineering/tasks/task_template.md`, `.agents/skills/inspect-ast/SKILL.md`.

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `tools/ast_mcp/tools.py` (`TOOL_DEFINITIONS`, `_DISPATCH_MAP`, and handlers):
    - **NEW `ast_get_map`** (`package?: str`): `_tool_get_map(*, arguments: dict[str, Any]) -> tuple[str, bool]` calling `get_module_map_markdown(package=package_arg)`.
    - **NEW `ast_get_modules`** (`package: str`, required): `_tool_get_modules(*, arguments: dict[str, Any]) -> tuple[str, bool]` calling `resolve_package_path(raw_path=package_arg)` + `get_package_modules_markdown(package_path=pkg_path)`.
    - **NEW `ast_get_imports`** (`path: str`, required): `_tool_get_imports(*, arguments: dict[str, Any]) -> tuple[str, bool]` calling `resolve_file_path(raw_path=path_arg)` + `get_module_imports_markdown(file_path=resolved)`.
    - **NEW `ast_get_test_func`** (`path: str`, `func_name: str`, both required): `_tool_get_test_func(*, arguments: dict[str, Any]) -> tuple[str, bool]` calling `resolve_file_path(raw_path=path_arg)` + `get_body_markdown(file_path=resolved, symbol_name=func_name)`.
    - **FIX `ast_get_impact`** (`symbol: str` required, `search_path?: str` optional): update `TOOL_DEFINITIONS` schema (`required: ["symbol"]`, optional `search_path`) and `_tool_get_impact` to call `find_impact_markdown(symbol_name=symbol_arg, search_paths=[_REPO_ROOT / search_path_arg] if search_path_arg else None)` matching `lib/workspace_search.py`.
  - `scripts/loop_detector.py`:
    - **NEW helper** `_check_ast_cli_advisory(*, cmd_line: str) -> str | None`: detects `inspect_ast.py` CLI invocations and returns a `[ADVISORY: PREFER_AST_MCP]` message mapping the CLI subcommand (`find`, `outline`, `signature`, `body`, `callers`, `subclasses`, `impact`, `tests`, `map`, `modules`, `imports`, `test-func`, `symbol`) to its equivalent `ast-inspector` MCP tool name.
    - Update `evaluate_tool_call` to append `_check_ast_cli_advisory` when `tool_name == "run_command"` (non-blocking `"decision": "allow"`, advisory in `"reason"` per `LL-IMP-020`), and update `_check_broad_view_advisory`, `MULTI_VIEW`, and `LOOP_PREVENTION_HOOK` hints to recommend `ast-inspector` MCP tools.
- **Design Decisions & Patterns:**
  - **Engine Reuse (Zero Duplication):** New MCP handlers wrap existing functions in `.agents/skills/inspect-ast/scripts/lib/` (`module_mapper.py`, `ast_extractor.py`) rather than reimplementing AST parsing.
  - **Stdio Purity Preserved:** `tools/ast_mcp/server.py` requires no protocol changes; all tool definitions and dispatch remain centralized in `tools/ast_mcp/tools.py`.
  - **Non-Blocking Advisory (`LL-IMP-020`):** `loop_detector.py` nudges CLI `inspect_ast.py` calls via `"decision": "allow"` + `"reason"` (never blocking fallback when an MCP server is offline) and keeps `inspect_ast.py` exempt from the exploration budget.
  - **Zero-Lookup Inline Schemas:** `.agents/AGENTS.md` and `.agents/skills/inspect-ast/SKILL.md` inline the compact `ServerName="ast-inspector"` tool/argument table so agents can invoke `call_mcp_tool` on the first turn without reading schema files.
- **Declarative Overrides & Behavior Suppression:** None.
- **Layering Check (`ARC-LAY`):** All modified code resides strictly in dev harness tooling (`tools/ast_mcp/`, `scripts/loop_detector.py`, `.agents/`, `docs/`); zero changes to `src/pacframework/`, `src/pacdesigner/`, or `demo_game/`.
- **Target Files & Work Packages:**
  - [x] **WP1: Extend `ast-inspector` MCP Tools & Fix `ast_get_impact`**
    - Source: `tools/ast_mcp/tools.py`, `tools/ast_mcp/DEV_README.md`
    - Tests: `tests/tools/test_ast_mcp_server.py`
    - Gate: `poetry run pytest tests/tools/test_ast_mcp_server.py` + `poetry run python run_qa.py --preflight`
  - [x] **WP2: PreToolUse CLI-to-MCP Advisory & MCP-First Directives**
    - Source: `scripts/loop_detector.py`, `.agents/AGENTS.md`, `docs/engineering/tasks/task_template.md`, `.agents/skills/inspect-ast/SKILL.md`
    - Tests: `tests/scripts/test_loop_detector.py`
    - Gate: `poetry run pytest tests/scripts/test_loop_detector.py` + `poetry run python run_qa.py --preflight`
  - [x] **WP3: Independent Subagent Audit & Full Quality Gate**
    - Verification: Independent read-only `research` subagent audit (`HRN-TSK-001`) + `poetry run python run_qa.py` (Full monolithic QA gate)
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ast_mcp/tools.py` | Source | 306 | +95 | Keep (≤500 LOC green zone) |
  | `scripts/loop_detector.py` | Source | 422 | +35 | Keep (≤500 LOC green zone; helper extraction preserves low complexity) |
  | `tests/tools/test_ast_mcp_server.py` | Test | 206 | +85 | Keep (≤500 LOC green zone) |
  | `tests/scripts/test_loop_detector.py` | Test | 291 | +55 | Keep (≤500 LOC green zone) |
- **ADR Reference:** None (extends existing `tools/ast_mcp/` harness tooling without changing product architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: `tools.ast_mcp` (MCP Server Tools & Protocol Docs)**
  - [MODIFY] [tools.py](file:///c:/ieu/projects/pointAndClick/tools/ast_mcp/tools.py) (added `ast_get_map`, `ast_get_modules`, `ast_get_imports`, `ast_get_test_func`; fixed `ast_get_impact` schema and `find_impact_markdown` kwargs)
  - [MODIFY] [DEV_README.md](file:///c:/ieu/projects/pointAndClick/tools/ast_mcp/DEV_README.md) (documented all 12 MCP tools in Section 2.3)
- [x] **Component: Harness Guardrails & Agent Directives**
  - [MODIFY] [loop_detector.py](file:///c:/ieu/projects/pointAndClick/scripts/loop_detector.py) (added `_check_ast_cli_advisory` emitting non-blocking `[ADVISORY: PREFER_AST_MCP]` for `inspect_ast.py` CLI calls; updated `BROAD_VIEW`, `MULTI_VIEW`, and `LOOP_PREVENTION_HOOK` hints to recommend `ast-inspector` MCP)
  - [MODIFY] [AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md) (prioritized `ast-inspector` MCP tools as primary across Sections 0, 2.4, and 5; inlined 12-tool `call_mcp_tool` schema table)
  - [MODIFY] [task_template.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/task_template.md) (updated 3-Stage Orientation Funnel guardrail to prioritize `ast-inspector` MCP)
  - [MODIFY] [SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md) (expanded Section 0 with all 12 MCP tools and JSON invocation examples; marked CLI sections as fallback-only)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_ast_mcp_server.py](file:///c:/ieu/projects/pointAndClick/tests/tools/test_ast_mcp_server.py) (updated schema assertion to 12 tools; added unit tests for `ast_get_impact`, `ast_get_map`, `ast_get_modules`, `ast_get_imports`, and `ast_get_test_func`)
  - [MODIFY] [test_loop_detector.py](file:///c:/ieu/projects/pointAndClick/tests/scripts/test_loop_detector.py) (updated broad-view/multi-view advisory assertions for MCP hints; added `test_loop_detector_ast_cli_advisory_prefers_mcp`)

### 3. Execution Log / Notes
- **WP1 Completed:** Extended `tools/ast_mcp/tools.py` with `ast_get_map`, `ast_get_modules`, `ast_get_imports`, and `ast_get_test_func`, and fixed `_tool_get_impact` to pass `symbol_name` and optional `search_paths` to `find_impact_markdown`. Verified with 25/25 passing tests in `test_ast_mcp_server.py` and clean `--preflight` (committed `2e3b6d29`).
- **WP2 Completed:** Added non-blocking `[ADVISORY: PREFER_AST_MCP]` in `scripts/loop_detector.py`, updated existing loop/broad-view hints to recommend `ast-inspector` MCP, and updated `.agents/AGENTS.md`, `task_template.md`, and `inspect-ast/SKILL.md` with MCP-first directives and inline 12-tool schemas. Verified with 10/10 passing tests in `test_loop_detector.py` and clean `--preflight` (committed `67c657f6`).
- **Independent Read-Only Subagent Audit (`f6322090-2c7d-4cd7-a14c-94ce1fbfedbe`):** Verdict **PASS** across all 8 changed files against Section I (AC1–AC5) and `HRN-TSK-001`. Confirmed 1:1 schema/doc parity across all 12 MCP tools, `LL-IMP-020` hook response compliance, zero duplication, and all modified Python modules $\le 500$ LOC (`tools.py`: 419, `loop_detector.py`: 461, `test_ast_mcp_server.py`: 281, `test_loop_detector.py`: 334). Applied two minor non-blocking polish fixes (`_tool_get_map` explicit `None` handling and `evaluate_tool_call` return docstring).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `test_ast_mcp_server.py` (25 passed) & `test_loop_detector.py` (10 passed) + full suite -> `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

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
  SUMMARY (183.33s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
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

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 45 agent steps
- **Phases (Tools & Turns):** Prep: 49 tools (3 user turns) | Impl: 76 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 19 calls (before first code edit) | Prep Orient: 49 calls
- **Total Tool Invocations:** 125
- **Top Tools:** `run_command`: 31 (24.8%), `edit_file`: 31 (24.8%), `read_file`: 30 (24.0%), `call_mcp_tool`: 13 (10.4%), `update_focus`: 12 (9.6%)
- **Code Churn:** +524 / -348 lines (Net: +176, Total: 872 across 10 files)
- **Read-to-Write Ratio:** 1.90 | **AST-to-View Ratio:** 0.47 | **Targeted Inspection Ratio:** 0.50

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (19 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Extensive file inspections (30 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Commit any post-audit code polish edits *before* executing the final `poetry run python run_qa.py` run so `build/qa_last_run.json` records the final code `git_head` without triggering `TSK-ARCH-006` during `finalize_task.py`.
- Native `ast-inspector` MCP calls (`ast_get_outline`, `ast_get_body`, `ast_get_signature`, `ast_find_tests`) completely replaced `inspect_ast.py` subprocesses throughout this session with zero subprocess overhead.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-271-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

