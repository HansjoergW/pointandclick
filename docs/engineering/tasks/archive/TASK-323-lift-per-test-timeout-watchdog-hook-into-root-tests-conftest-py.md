---
id: TASK-323
title: Lift Per-Test Timeout Watchdog Hook into Root tests/conftest.py
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-323: Lift Per-Test Timeout Watchdog Hook into Root tests/conftest.py."
tags: [task, harness_optimization]
---

# TASK-323: Lift Per-Test Timeout Watchdog Hook into Root tests/conftest.py

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Trigger Retrospective: [TASK-322](../archive/TASK-322-implement-designer-new-scene-dialog-unsaved-changes-exit-guard-and-load-time-static-object-mirroring.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-TST-003`, `CDE-TST-006`, `CDE-TST-007`, `CDE-TST-011`, `CDE-PYT-004`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `9ff9c84e-9c4d-459b-afc1-7dbae7c187b4`
  - **Implementation Conversation ID:** `9ff9c84e-9c4d-459b-afc1-7dbae7c187b4`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-323-thoughts.md](../../../scratch/TASK-323-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-323-preparation-logs.zip](./TASK-323-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-323-logs.zip](./TASK-323-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-323-retro-logs.zip](./TASK-323-retro-logs.zip) (Optional)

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
Eliminate silent indefinite hangs in headless PySide6 unit tests (observed during `TASK-322` when `MainWindow.closeEvent` triggered a modal `QMessageBox` during `qtbot` teardown) by lifting and deduplicating the existing 20s per-test `pytest_runtest_protocol` watchdog hook from the two E2E `conftest.py` files into root `tests/conftest.py`. Every pytest test under `tests/` (unit, integration, compliance, and E2E) will automatically inherit fail-fast timeout protection with full thread traceback dumps and zero new third-party dependencies.

### 2. Functional & Technical Acceptance Criteria
- [x] Root `tests/conftest.py` defines a single `@pytest.hookimpl(hookwrapper=True) def pytest_runtest_protocol(...)` watchdog enforcing a hard 60s last-resort per-test timeout (covering setup, call, and teardown) for all tests collected under `tests/`.
- [x] When `--slowmo > 0` is supplied (for visual E2E debugging), the watchdog automatically scales to `120.0s`; when `--slowmo` is absent or `0` (such as unit test runs), it defaults safely to `60.0s` without raising `ValueError`.
- [x] On timeout, the watchdog writes the offending `item.nodeid` and `faulthandler.dump_traceback(all_threads=True)` to `build/test_timeout_last.log`, prints a concise diagnostic line to stdout (`os.write(1, ...)`), and terminates via `os._exit(1)`.
- [x] The duplicated `pytest_runtest_protocol` hooks (and now-unused `faulthandler`/`threading` imports) are cleanly removed from `tests/functional/e2e/pacdesigner/conftest.py` and `tests/functional/e2e/pacframework/conftest.py`.
- [x] A targeted unit/dry-run verification confirms the watchdog helper resolves timeout durations cleanly (60s default, 120s slowmo) and triggers timeout handling deterministically without affecting normal test execution.
- [x] Full `poetry run python run_qa.py` passes cleanly (15/15) with zero compliance violations.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-322` Retrospective — headless Qt `MainWindow.closeEvent` modal dialog caused `test_undo_shortcut_filter.py` (under `tests/functional/unit/pacdesigner/app/`) to hang indefinitely (>6 min) because the existing 20s `pytest_runtest_protocol` watchdog only existed inside `tests/functional/e2e/*/conftest.py`.
- **Affected Skills / Scripts / Rules:** `tests/conftest.py`, `tests/functional/e2e/pacdesigner/conftest.py`, `tests/functional/e2e/pacframework/conftest.py`.

- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `tests/conftest.py`:
    - Add helper `_resolve_test_timeout_seconds(*, config: pytest.Config) -> float` (returns `120.0` if `--slowmo` option is registered and `> 0`, else `60.0`; safely handles `ValueError` if `--slowmo` is not registered when running a subset of tests outside `tests/functional/e2e/`).
    - Add helper `_handle_test_timeout(*, nodeid: str, timeout_s: float, log_path: Path = Path("build") / "test_timeout_last.log") -> None` (writes offending `nodeid` + `faulthandler.dump_traceback(all_threads=True)` to `log_path`, emits a concise stdout diagnostic via `os.write(1, ...)`, and exits via `os._exit(1)`). Allowing `log_path` injection ensures isolated deterministic testing via `tmp_path` (`CDE-TST-007`).
    - Add `@pytest.hookimpl(hookwrapper=True) def pytest_runtest_protocol(item: pytest.Item, nextitem: pytest.Item | None) -> Generator[None, None, None]:` using `threading.Timer(timeout_s, lambda: _handle_test_timeout(nodeid=item.nodeid, timeout_s=timeout_s))`.
  - `tests/functional/e2e/pacdesigner/conftest.py` & `tests/functional/e2e/pacframework/conftest.py`:
    - Remove duplicated `pytest_runtest_protocol` hooks and unused `faulthandler`/`threading` imports (keep `os` where still used for `QT_QPA_PLATFORM` / remove if unused).
- **Design Decisions & Patterns:**
  - **Single Root Hook (DRY & Zero Dependencies):** Consolidating into root `tests/conftest.py` avoids adding `pytest-timeout` as a new dependency while protecting all unit, compliance, tools, and E2E tests uniformly.
  - **Safe `--slowmo` Lookup:** Since `--slowmo` is registered in `tests/functional/e2e/conftest.py`, running `pytest tests/functional/unit/...` alone does not register `--slowmo`. `_resolve_test_timeout_seconds` catches `ValueError` from `config.getoption("--slowmo")` and falls back to `60.0s` cleanly.
  - **No Slow Test False Positives:** 60.0s acts as last-resort hang protection (preventing infinite unattended blocks while giving safe headroom under parallel `run_qa.py` CPU load for subprocess-heavy tests such as `test_inspect_ast_impact_command`, which runs ~19.3s standalone).
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - [x] **WP1: Lift & Deduplicate Per-Test Watchdog Hook + Verification Test**
    - Source / Harness: `tests/conftest.py`, `tests/functional/e2e/pacdesigner/conftest.py`, `tests/functional/e2e/pacframework/conftest.py`
    - Tests: `tests/functional/integration/pacframework/test_conftest_watchdog.py` (NEW — compliant with `CDE-TST-003-C-01` & `CDE-TST-006-C-01`; verifies `_resolve_test_timeout_seconds` handles missing/zero/positive `--slowmo`, verifies `_handle_test_timeout` writes traceback logs to `tmp_path` and calls `os._exit(1)`, and verifies the watchdog cancels cleanly on normal test completion)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Compliance, Independent Audit & Full Quality Gate**
    - Verification: Independent read-only subagent audit (`research`, `Model="flash"`) + `poetry run python run_qa.py` (confirming 15/15 PASS and zero false-positive timeouts across the entire test suite) -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tests/conftest.py` | Test | 56 | +35 | Keep (green zone, ~91 LOC) |
  | `tests/functional/e2e/pacdesigner/conftest.py` | Test | 136 | -25 | Keep (green zone, ~111 LOC) |
  | `tests/functional/e2e/pacframework/conftest.py` | Test | 127 | -30 | Keep (green zone, ~97 LOC) |
  | `tests/functional/integration/pacframework/test_conftest_watchdog.py` | Test | 0 (NEW) | +60 | New focused integration test |
- **ADR Reference:** None required (internal pytest harness deduplication).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Test Harness (`tests/`)**
  - [MODIFY] [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/conftest.py) — Added `_resolve_test_timeout_seconds`, `_handle_test_timeout`, and root `@pytest.hookimpl(hookwrapper=True) def pytest_runtest_protocol`.
  - [MODIFY] [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacdesigner/conftest.py) — Removed duplicated `pytest_runtest_protocol` hook and unused `faulthandler`/`threading` imports (retained `os` for `QT_QPA_PLATFORM`).
  - [MODIFY] [conftest.py](file:///c:/ieu/projects/pointAndClick/tests/functional/e2e/pacframework/conftest.py) — Removed duplicated `pytest_runtest_protocol` hook and unused `faulthandler`/`os`/`threading` imports.

#### Test Code Changes (New & Modified Tests)
- [x] **Integration & Smoke Tests**
  - [NEW] [test_conftest_watchdog.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/pacframework/test_conftest_watchdog.py) — Verifies `_resolve_test_timeout_seconds` (missing/zero/None/positive `--slowmo`), `_handle_test_timeout` (traceback log writing to `tmp_path`, stdout diagnostic, `os._exit(1)`), and `pytest_runtest_protocol` daemon timer start/cancel lifecycle.

### 3. Execution Log / Notes
- **WP1:** Lifted per-test timeout watchdog into root `tests/conftest.py`, removed duplicated hooks from both E2E `conftest.py` modules, and added 5 integration tests in `tests/functional/integration/pacframework/test_conftest_watchdog.py` (all 5 passing). Fixed Ruff `SIM105` (`contextlib.suppress(StopIteration)`) and verified `--preflight` clean.
- **WP2 (Independent Audit):** Read-only `research` subagent (`flash`) audited all changed files on `chore/task-323-root-test-timeout-watchdog` against Section I (`WHAT`) and `CDE-TST-003`/`006`/`007`/`008`/`011` + `CDE-PYT-004`. Verdict: **PASS** (zero defects, zero duplicate `pytest_runtest_protocol` hooks across `tests/`, LF line endings verified).
- **WP2 (Timeout Tuning):** First full `run_qa.py` run confirmed `test_inspect_ast_impact_command` (19.30s standalone) exceeded 20.0s under parallel CPU load. Per user decision, raised default last-resort timeout to `60.0s` (keeping `120.0s` for `--slowmo > 0`) and updated tests/task spec accordingly.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit & Integration Tests:** Targeted watchdog integration tests (`5 passed`) + full suite -> `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** Full 15/15 QA gate -> `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY (100.86s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.46s)
  [PASS]  Ruff Lint Check (Framework) (0.36s)
  [PASS]  Pyright Type Check (Framework) (46.19s)
  [PASS]  ASE Static Compliance Check (50.99s)
  [PASS]  Pytest Functional (Framework) (62.75s)
  [PASS]  Pytest E2E (Scene Designer) (19.37s)
  [PASS]  Pytest E2E (Framework) (13.34s)
  [PASS]  Pytest Tools (55.49s)
  [PASS]  Pytest Repository Scripts (16.80s)
  [PASS]  Pytest Agent Skills (51.10s)
  [PASS]  Ruff Format Check (Demo Game) (0.24s)
  [PASS]  Ruff Lint Check (Demo Game) (0.24s)
  [PASS]  Pyright Type Check (Demo Game) (6.55s)
  [PASS]  Pytest Functional (Demo Game) (17.59s)
  [PASS]  Pytest Compliance (Demo Game) (12.03s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 49 agent steps
- **Phases (Tools & Turns):** Prep: 33 tools (4 user turns) | Impl: 40 tools (3 user turns)
- **Orientation Overhead:** Impl Orient: 7 calls (before first code edit) | Prep Orient: 33 calls
- **Total Tool Invocations:** 73
- **Top Tools:** `read_file`: 23 (31.5%), `run_command`: 19 (26.0%), `edit_file`: 14 (19.2%), `update_focus`: 9 (12.3%), `update_steps`: 5 (6.8%)
- **Code Churn:** +320 / -197 lines (Net: +123, Total: 517 across 6 files)
- **Read-to-Write Ratio:** 2.70 | **AST-to-View Ratio:** 0.04 | **Targeted Inspection Ratio:** 0.09

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited against `docs/engineering/lessons_learned.md` (`last_audited_task: TASK-323`). Calibrating root per-test watchdogs under concurrent `run_qa.py` load requires headroom above single-test subprocess peaks (`test_inspect_ast_impact_command` runs ~19.3s standalone; 60s default last-resort threshold avoids false positives while still preventing infinite hangs).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-323-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

