---
id: TASK-275
title: Parallelize Read-Only QA Checks and Eliminate Duplicate E2E Execution in run_qa
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-275: Parallelize Read-Only QA Checks and Eliminate Duplicate E2E Execution in run_qa."
tags: [task, harness_optimization]
---

# TASK-275: Parallelize Read-Only QA Checks and Eliminate Duplicate E2E Execution in run_qa

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: Full `run_qa.py` takes ~180s and `--preflight` takes ~33s because all 14 read-only checks execute sequentially in `tools/runqa/cli.py`, and `Pytest Functional (Framework)` runs `tests/functional/e2e/pacdesigner/` which is then executed a second time by `Pytest E2E (Scene Designer)`.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `93e65e55-2b4a-4b49-83a0-4dde5c95164b`
  - **Implementation Conversation ID:** `93e65e55-2b4a-4b49-83a0-4dde5c95164b`
  - **Retrospective Conversation ID:** `93e65e55-2b4a-4b49-83a0-4dde5c95164b`
  - **Design & Thought Log:** [TASK-275-thoughts.md](../../../scratch/TASK-275-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-275-preparation-logs.zip](./TASK-275-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-275-logs.zip](./TASK-275-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-275-retro-logs.zip](./TASK-275-retro-logs.zip) (Optional)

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
Speed up `run_qa.py` (both `--preflight` and full QA modes) without adding third-party dependencies by:
1. Executing mutating pre-checks first (`auto_format_codebase`, then consolidating or parallelizing the 3 independent index updates `code_index.json`, `test_index.json`, `module_map.md`).
2. Running all independent read-only verification checks concurrently via stdlib `concurrent.futures.ThreadPoolExecutor`, while keeping GUI/OpenGL suites (`Pytest Functional (Framework)` and `Pytest E2E (Scene Designer)`) serialized relative to each other to avoid Windows Qt/OpenGL contention.
3. Buffering per-check raw logs in memory and flushing them to `build/qa_last_run.log` in deterministic suite order so output never interleaves.
4. Eliminating duplicate execution of `tests/functional/e2e/pacdesigner/` between `Pytest Functional (Framework)` and `Pytest E2E (Scene Designer)`.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (2-Phase Execution):** Mutating pre-checks finish before any read-only verification check starts; read-only static checks and headless pytest suites run concurrently via stdlib `ThreadPoolExecutor` (with an optional `--serial` / `--workers` flag if needed).
- [x] **AC2 (GUI/OpenGL Isolation & No Duplicate E2E):** `Pytest Functional (Framework)` excludes `tests/functional/e2e/pacdesigner/` (or runs E2E once without duplication), and GUI/OpenGL suites do not run concurrently with each other.
- [x] **AC3 (Deterministic Output & Logs):** Summary table order, JSON output (`--json`), exit code semantics, `build/qa_last_run.json` stamp, and `build/qa_last_run.log` section ordering remain deterministic with zero interleaved output.
- [x] **AC4 (Measured Speedup & Verification):** Unit tests under `tests/tools/` cover parallel execution, deterministic log ordering, and GUI lane serialization; `--preflight` and full `run_qa.py` show measurable wall-clock speedup and pass all checks.
- [x] **AC5 (`pytest-xdist` Functional Suite Parallelization):** `pytest-xdist` is added to dev dependencies (`pyproject.toml`, `docs/product/architecture/tech_stack.md`), `Pytest Functional (Framework)` runs with `-n 4 --dist loadscope` by default (omitted in `--serial` mode), coverage remains ≥90%, and full `run_qa.py` passes with further wall-clock reduction.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** Sequential execution bottleneck in `tools/runqa/cli.py` (~180s full QA, ~33s preflight) and duplicate E2E execution in `tools/runqa/runner.py`.
- **Affected Skills / Scripts / Rules:** `tools/runqa/cli.py`, `tools/runqa/runner.py`, `tools/runqa/prechecks.py`, `tools/runqa/models.py`, `tests/tools/` (unit tests for `tools.runqa`).

- **Data Model Changes:**
  - `CheckSpec` dataclass (`frozen=True, kw_only=True`) in `tools/runqa/models.py`:
    - `name: str`
    - `command: list[str]`
    - `cwd: str = "."`
    - `lane: Literal["parallel", "gui_serial"] = "parallel"`
  - `CheckResult` dataclass (`kw_only=True`) in `tools/runqa/models.py`:
    - Add `log_block: str = ""` (complete formatted header + captured stdout/stderr for deterministic `build/qa_last_run.log` flushing).
    - Add `duration_seconds: float = 0.0` (measured wall-clock duration per check).

- **Interface & API Changes:**
  - `tools/runqa/runner.py`:
    - `build_check_suite(*, is_preflight: bool, demo_python: str) -> list[CheckSpec]`:
      - Adds `--ignore=tests/functional/e2e/pacdesigner` to `Pytest Functional (Framework)` (verified: coverage remains 92% ≥ 90% from unit + integration tests alone).
      - Assigns `lane="gui_serial"` to `Pytest Functional (Framework)` and `Pytest E2E (Scene Designer)`; all other 12 static and headless pytest checks use `lane="parallel"`.
    - `run_check(*, name: str, command: list[str], cwd: str = ".", verbose: bool = False, separator: str = SEPARATOR, emit_output: bool = True) -> CheckResult`:
      - Always captures `stdout=PIPE, stderr=STDOUT` (`text=True, errors="replace"`) and measures `duration_seconds`.
      - Builds `log_block = header + raw_output` and parses failure diagnostics into `CheckResult.diagnostics`.
      - When `emit_output=False` (worker execution in parallel mode), performs **zero** file writes (`append_to_raw_log`) and **zero** `print()` calls so workers cannot interleave output.
  - `tools/runqa/executor.py` (new cohesive submodule):
    - `execute_check_suite(*, checks: list[CheckSpec], serial: bool = False, max_workers: int | None = None, separator: str = SEPARATOR) -> list[CheckResult]`:
      - In `serial=True` mode: runs checks sequentially in order.
      - In parallel mode (default): runs all `lane="parallel"` checks concurrently via `concurrent.futures.ThreadPoolExecutor` alongside a single chained worker task that executes all `lane="gui_serial"` checks sequentially (preventing Windows Qt/OpenGL contention).
      - Stores results in a pre-sized list indexed by original `checks` position (`ordered_results[idx] = result`), guaranteeing deterministic order regardless of completion timing.
  - `tools/runqa/prechecks.py`:
    - Consolidate the 3 separate index subprocesses (`auto_update_code_index`, `auto_update_test_index`, `auto_update_module_map`) into a single `python -m tools.indexing` invocation inside `run_quiet_prechecks` / verbose pre-checks (saving 2 Python startup overheads).
  - `tools/runqa/cli.py`:
    - Add `--serial` flag (forces sequential execution for debugging) and optional `--workers <N>` flag.
    - `--verbose` uses buffered deterministic output (prints each check's `log_block` in exact suite order on the main thread after execution, rather than interleaved live streaming).
    - Main-thread flush phase writes all `res.log_block` entries sequentially to `build/qa_last_run.log` and prints failure diagnostics / summary table (or `--json` payload) in exact suite order.
  - `tools/runqa/reporter.py`:
    - Include per-check duration in summary table lines (e.g. `[PASS]  Pyright Type Check (Framework) (4.2s)`) and `duration_seconds` in `--json` check items.

- **Design Decisions & Patterns:**
  - **Stdlib-Only Concurrency:** Use `concurrent.futures.ThreadPoolExecutor` (each check spawns an external subprocess, so threads release the GIL immediately — zero new dependencies).
  - **2-Phase Split:** Phase 1 (mutating pre-checks: Ruff format/fix + `tools.indexing`) strictly completes before Phase 2 (read-only checks) begins.
  - **Two-Lane Scheduling:** GUI/OpenGL suites (`Pytest Functional (Framework)` + `Pytest E2E (Scene Designer)`) share a single serial lane while all 12 static and headless pytest checks run concurrently in the parallel pool.
  - **Main-Thread Deterministic Flush:** Workers are pure buffered functions (`emit_output=False`); only the main thread writes `build/qa_last_run.log` and `stdout`, eliminating all race conditions and interleaved diagnostics.
  - **Coverage Policy Confirmation:** Unit and integration tests under `tests/functional/` (excluding `tests/functional/e2e/pacdesigner`) already achieve **92% coverage** (`854 passed`), identical to the previous run with E2E included.

- **Declarative Overrides & Behavior Suppression:** None (CLI flags `--serial` and `--workers` control execution mode declaratively).

- **Target Files & Work Packages:**
  - [x] **WP1: Buffered `CheckSpec`/`CheckResult`, Parallel `executor.py`, and Pre-check Consolidation**
    - Source: `tools/runqa/models.py`, `tools/runqa/runner.py`, `tools/runqa/executor.py` (new), `tools/runqa/prechecks.py`
    - Tests: `tests/tools/runqa/test_parallel_executor.py` (new)
    - Gate: `poetry run pytest tests/tools/runqa/ tests/tools/ase_compliance/test_qa_*.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Wire `cli.py` Main-Thread Ordered Flush, `--serial`/`--workers`, and Reporter Durations**
    - Source: `tools/runqa/cli.py`, `tools/runqa/reporter.py`, `tools/runqa/__init__.py`
    - Tests: `tests/tools/runqa/test_parallel_executor.py`, `tests/tools/ase_compliance/test_qa_preflight_compliance.py`, `tests/tools/ase_compliance/test_qa_stamp_hash.py`
    - Gate: `poetry run pytest tests/tools/runqa/ tests/tools/ase_compliance/test_qa_*.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Independent Subagent Audit & Full QA Gate (Benchmarking Speedup)**
    - Verification: Independent read-only `research` subagent audit + `poetry run python run_qa.py` (record before/after wall-clock timings in Section II.3) -> final atomic commit
  - [x] **WP4: Add `pytest-xdist` (`-n 4 --dist loadscope`) for `Pytest Functional (Framework)`**
    - Source: `pyproject.toml`, `poetry.lock`, `docs/product/architecture/tech_stack.md`, `tools/runqa/runner.py`, `tools/runqa/cli.py`
    - Tests: `tests/tools/runqa/test_runner.py`, `tests/tools/ase_compliance/test_qa_preflight_compliance.py`
    - Gate: Targeted pytest + full `poetry run python run_qa.py` (verify ≥90% coverage & benchmark speedup) -> `git commit`

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/runqa/models.py` | Source | 22 | +20 | Keep |
  | `tools/runqa/runner.py` | Source | 270 | +15 | Keep (executor split into `executor.py`) |
  | `tools/runqa/executor.py` | Source | 0 (new) | +95 | Keep (new cohesive scheduling module) |
  | `tools/runqa/prechecks.py` | Source | 106 | -15 | Keep (consolidates 3 index subprocesses) |
  | `tools/runqa/cli.py` | Source | 121 | +35 | Keep |
  | `tools/runqa/reporter.py` | Source | 91 | +10 | Keep |
  | `tools/runqa/__init__.py` | Source | 52 | +5 | Keep |
  | `tests/tools/runqa/test_parallel_executor.py` | Test | 0 (new) | +140 | Keep (new dedicated test file under whitelisted `tests/tools/`) |
- **ADR Reference:** None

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
- [x] **WP1 — Buffered Models, Two-Lane Executor & Pre-check Consolidation**
  - [MODIFY] [models.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/models.py) — Added `CheckSpec` (`lane: Literal["parallel", "gui_serial"]`) and `CheckResult.log_block` + `duration_seconds`.
  - [MODIFY] [runner.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/runner.py) — Updated `build_check_suite` to return `CheckSpec` with `--ignore=tests/functional/e2e/pacdesigner` and `gui_serial` lane tagging; added `emit_output` flag and duration/log buffering to `run_check`.
  - [NEW] [executor.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/executor.py) — Implemented `execute_check_suite` with stdlib `ThreadPoolExecutor`, `gui_serial` lane isolation, and deterministic result ordering.
  - [MODIFY] [prechecks.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/prechecks.py) — Added single-subprocess `auto_update_indices`.
  - [MODIFY] [cli.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/cli.py) — Updated check loop to unpack `CheckSpec`.
- [x] **WP2 — CLI Parallel Execution, Main-Thread Ordered Flush & Reporter Timings**
  - [MODIFY] [cli.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/cli.py) — Wired `execute_check_suite`, `--serial`/`--workers`, `_flush_results` deterministic main-thread log/diagnostic flushing, and `auto_update_indices`.
  - [MODIFY] [reporter.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/reporter.py) — Added per-check `duration_seconds` to summary table and JSON report.
  - [MODIFY] [__init__.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/__init__.py) — Exported `CheckSpec`, `execute_check_suite`, and `auto_update_indices`.
- [x] **WP4 — `pytest-xdist` Functional Parallelization**
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml) & `poetry.lock` — Added `pytest-xdist ^3.8.0` dev dependency.
  - [MODIFY] [tech_stack.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/tech_stack.md) — Documented `pytest-xdist` under Section 2.
  - [MODIFY] [runner.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/runner.py) & [cli.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/cli.py) — Added `serial: bool = False` to `build_check_suite`, passing `-n 4 --dist loadscope` to `Pytest Functional (Framework)` when not serial.

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 — Unit Tests**
  - [NEW] [test_parallel_executor.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_parallel_executor.py)
  - [MODIFY] [test_qa_preflight_compliance.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_qa_preflight_compliance.py)
  - [MODIFY] [test_cli.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_cli.py)
  - [MODIFY] [test_runner.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_runner.py)
- [x] **WP2 — Unit Tests**
  - [MODIFY] [test_cli.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_cli.py) — Added deterministic main-thread flush, `--serial`, `--workers`, and `duration_seconds` tests.
- [x] **WP4 — Unit Tests & Isolation Fix**
  - [MODIFY] [test_qa_preflight_compliance.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_qa_preflight_compliance.py) — Asserted `-n 4 --dist loadscope` default and omission in `serial=True` mode.
  - [MODIFY] [test_drawable_projection.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py) — Added `autouse=True` fixture calling `reset_canvas_projector_registries()` to eliminate hidden test-order coupling exposed by isolated xdist workers.

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `CheckSpec`, buffered `run_check(..., emit_output=False)`, two-lane `execute_check_suite`, and single-subprocess `auto_update_indices`. Targeted tests (`37 passed`) and serial `run_qa.py --preflight` (`31.94s`) passed.
- **WP2 Completed:** Wired `cli.py` to `execute_check_suite` with `_flush_results` main-thread deterministic flushing, `--serial`/`--workers` flags, and per-check durations in `reporter.py`. Targeted tests (`38 passed`) passed; `--preflight` dropped from `31.94s` (serial w/ pre-checks) to `23.17s` (parallel w/ pre-checks; `28.91s` for `--preflight --serial --check-only`).
- **WP3 & Independent Subagent Audit (`e8d50170-0f3d-44e7-9636-dc645166ce9c`):** Audit verdict **PASS** across all 11 changed files. Cleaned up 3 unused superseded single-index helpers (`auto_update_code_index`, `auto_update_test_index`, `auto_update_module_map`) per the "No Legacy Shims" guardrail. Full parallel `run_qa.py` passed all 14 checks in **`114.53s`** vs. **`183.89s`** serial baseline (**~38% faster / 1.61x speedup**; all 12 parallel checks finished completely in the shadow of the `112.24s` GUI serial lane).
- **WP4 Completed (`pytest-xdist`):** Added `pytest-xdist ^3.8.0` (`-n 4 --dist loadscope` for `Pytest Functional (Framework)`, omitted in `--serial`). Fixed hidden test-order dependency in `test_drawable_projection.py` exposed by isolated workers. Full `run_qa.py` passed all 14 checks in **`73.70s`** (**-110.19s / -60.0% / 2.50x speedup** vs. `183.89s` serial baseline).

#### Parallel vs. Serial Benchmark Comparison
| Configuration | Full `run_qa.py` Wall-Clock | `Pytest Functional (Framework)` | Speedup vs. Serial |
| :--- | :---: | :---: | :---: |
| **Serial Baseline** (before TASK-275) | **183.89s** | ~107s+ (incl. dup E2E) | 1.00x |
| **Parallel Runner Only** (WP1–WP3, no xdist) | **114.53s** | 107.32s | **1.61x (-37.7%)** |
| **Parallel Runner + `pytest-xdist` (`-n 4`)** (WP4) | **73.70s** | **66.12s** | **2.50x (-60.0% / -110.2s)** |

- **`run_qa.py --preflight`:** `31.94s` (serial w/ pre-checks) → **`23.17s`** (parallel w/ pre-checks, **1.38x / -27.5%**).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted `tests/tools/runqa/` + `test_qa_*.py` (`38 passed`) + full `run_qa.py` suites -> `poetry run pytest tests/`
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
  SUMMARY (73.70s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.33s)
  [PASS]  Ruff Lint Check (Framework) (0.33s)
  [PASS]  Pyright Type Check (Framework) (42.99s)
  [PASS]  ASE Static Compliance Check (39.05s)
  [PASS]  Pytest Functional (Framework) (66.12s)
  [PASS]  Pytest E2E (Scene Designer) (4.80s)
  [PASS]  Pytest Tools (36.30s)
  [PASS]  Pytest Repository Scripts (16.14s)
  [PASS]  Pytest Agent Skills (53.39s)
  [PASS]  Ruff Format Check (Demo Game) (0.40s)
  [PASS]  Ruff Lint Check (Demo Game) (0.44s)
  [PASS]  Pyright Type Check (Demo Game) (7.97s)
  [PASS]  Pytest Functional (Demo Game) (20.08s)
  [PASS]  Pytest Compliance (Demo Game) (14.24s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 17 user turns / 125 agent steps
- **Phases (Tools & Turns):** Prep: 48 tools (5 user turns) | Impl: 230 tools (12 user turns)
- **Orientation Overhead:** Impl Orient: 29 calls (before first code edit) | Prep Orient: 48 calls
- **Total Tool Invocations:** 278
- **Top Tools:** `edit_file`: 99 (35.6%), `run_command`: 50 (18.0%), `read_file`: 49 (17.6%), `update_focus`: 33 (11.9%), `call_mcp_tool`: 23 (8.3%)
- **Code Churn:** +1474 / -1054 lines (Net: +420, Total: 2528 across 37 files)
- **Read-to-Write Ratio:** 0.90 | **AST-to-View Ratio:** 0.47 | **Targeted Inspection Ratio:** 0.49

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (29 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (6 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (49 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Isolated Worker Registry Initialization:** Running pytest under `pytest-xdist` immediately surfaces hidden test-order dependencies on global registries (e.g. `test_drawable_projection.py` relying on `register_default_canvas_projectors()` having been called by an earlier test). Unit test modules targeting registry-backed functions should include an `autouse=True` reset/registration fixture.
- **Two-Lane Subprocess Parallelism + Main-Thread Flush:** Keeping subprocess workers pure (`emit_output=False`) and flushing buffered `log_block` and diagnostics on the main thread in deterministic `CheckSpec` order delivers 2.5x speedup with zero interleaved log corruption.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-275-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

