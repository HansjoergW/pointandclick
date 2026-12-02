---
id: TASK-293
title: Implement Framework E2E Use Cases for Platform Services and CLI (UC-FW-010 to UC-FW-012)
type: task
status: active
task_type: GENERAL
description: "Task TASK-293: Implement Framework E2E Use Cases for Platform Services and CLI (UC-FW-010 to UC-FW-012)."
tags: [task, general]
---

# TASK-293: Implement Framework E2E Use Cases for Platform Services and CLI (UC-FW-010 to UC-FW-012)

## metadata
- **Status:** COMPLETED
- **Task Type:** GENERAL
- **References:** 
  - Prerequisite Tasks: [TASK-290](../archive/TASK-290-establish-framework-e2e-testing-foundation-and-uc-fw-001-prototype.md), [TASK-291](./TASK-291-implement-framework-e2e-use-cases-for-core-rendering-camera-and-navigation-uc-fw-003-to-uc-fw-006.md), [TASK-292](./TASK-292-implement-framework-e2e-use-cases-for-gameplay-narrative-and-ui-uc-fw-007-to-uc-fw-009.md)
  - Target Specifications: [FW-AUDIO.md](../../../product/specs/fw/FW-AUDIO.md), [FW-SAVEGAME.md](../../../product/specs/fw/FW-SAVEGAME.md), [FW-I18N.md](../../../product/specs/fw/FW-I18N.md), [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) *(Note: `FW-LPC-CLI` is explicitly out of scope until `TASK-249`)*
  - Framework E2E Coverage SSOT: [docs/product/usecases/fw/e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml)
  - Active Guidelines: [tests.md](../../guidelines/tests.md) (`CDE-FW-E2E-001`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `1adc00c4-711e-426e-b4cd-4cac3474aab4`
  - **Implementation Conversation ID:** `c79c0415-d494-4142-9404-8b45c583e6d6`
  - **Retrospective Conversation ID:** `c79c0415-d494-4142-9404-8b45c583e6d6`
  - **Design & Thought Log:** [TASK-293-thoughts.md](../../../scratch/TASK-293-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-293-preparation-logs.zip](./TASK-293-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-293-logs.zip](./TASK-293-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-293-retro-logs.zip](./TASK-293-retro-logs.zip) (Optional)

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
Implement the pre-authored `DRAFT` Use Cases `UC-FW-010` through `UC-FW-012` (introducing composable `PlatformAppDriver` and `CliAppDriver` facades + sandbox audio/i18n overlays, flipping UC status `draft` → `approved`, and completing `e2e_coverage.yaml`) across Cluster 3: `FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, and `FW-CLI`. `F-FW-LPC-CLI-*` is explicitly out of scope (deferred to `TASK-249`, recorded as `skipped` in `e2e_coverage.yaml`).

### 2. Functional & Technical Acceptance Criteria
- [x] **UC-FW-010 (`Player`):** Implement [UC-FW-010](../../../product/usecases/fw/UC-FW-010-audio-mixing-crossfades-and-emitters.md) in `tests/functional/e2e/pacframework/test_e2e_fw_audio.py` (using sandbox audio overlay + `HeadlessAudioDriver` telemetry) and flip its status to `approved`.
- [x] **UC-FW-011 (`Player`):** Implement [UC-FW-011](../../../product/usecases/fw/UC-FW-011-savegame-and-i18n-switching.md) in `tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py` (using sandbox `tmp_path` save dir + `add_i18n_to_sandbox`) and flip its status to `approved`.
- [x] **UC-FW-012 (`CLI User`):** Implement `CliAppDriver` (`tests/functional/e2e/pacframework/support/cli_driver.py`) + [UC-FW-012](../../../product/usecases/fw/UC-FW-012-developer-cli-workflows.md) in `tests/functional/e2e/pacframework/test_e2e_fw_cli.py` covering `FW-CLI` (`pac info`, `pac schema export`, `pac preview`, `pac sprite build`), and flip its status to `approved`. `F-FW-LPC-CLI-*` is explicitly out of scope.
- [x] **100% `fw` Coverage SSOT & Compliance:** All remaining constraints in `FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, `FW-CLI` (and `skipped` dispositions for out-of-scope `FW-LPC-CLI`) are registered in `docs/product/usecases/fw/e2e_coverage.yaml` with exact 5-char SHA hashes, `poetry run python -m tools.ase_compliance e2e-coverage --context fw` reports 0 errors and 0 uncovered items, and `poetry run python run_qa.py` passes.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None (`docs/` and `tests/` only).
- **Interface & API Changes:**
  - New `PlatformAppDriver` (`tests/functional/e2e/pacframework/support/platform_driver.py`, exposed as `gameplay_driver.platform`) providing: `save_to_slot(*, slot: int)`, `load_from_slot(*, slot: int)`, `switch_language(*, lang: str)`, `resolve_translation(*, key: str)`, `set_bus_volume(*, bus: str, volume: float)`, `set_muted(*, muted: bool)`, and `active_audio_tracks`.
  - New `CliAppDriver` (`tests/functional/e2e/pacframework/support/cli_driver.py`) + `cli_driver` pytest fixture in `tests/functional/e2e/pacframework/conftest.py` exposing `step(description: str)`, `run_pac(*, args: list[str])`, `assert_exit_code(*, code: int)`, `stdout`, and sandbox path helpers.
  - Extend `tests/functional/e2e/pacframework/support/synthetic_game_fixture.py` with `add_audio_to_sandbox(...)` and `add_i18n_to_sandbox(...)` overlay helpers.
- **Design Decisions & Patterns:**
  - **Composable Sub-Driver & Sandbox Overlay Pattern:** Keeps `gameplay_driver.py` lean and `tests/functional/support/resources/` immutable.
  - **Explicit Scope Boundary:** `F-FW-LPC-CLI-*` is out of scope until `TASK-249` implements `pac lpc setup`.
  - Strict adherence to `CDE-FW-E2E-001` (`FrameworkE2ETestingRule`) and `HeadlessAudioDriver` telemetry.
- **Target Files & Work Packages:**
  - [x] **WP1: `PlatformAppDriver` + Sandbox Overlays + `UC-FW-010` (`FW-AUDIO`) & `UC-FW-011` (`FW-SAVEGAME`, `FW-I18N`)**
    - Use Cases (status `draft` → `approved`): `docs/product/usecases/fw/UC-FW-010-audio-mixing-crossfades-and-emitters.md`, `docs/product/usecases/fw/UC-FW-011-savegame-and-i18n-switching.md`
    - Support & Tests: `tests/functional/e2e/pacframework/support/platform_driver.py`, `tests/functional/e2e/pacframework/support/gameplay_driver.py`, `tests/functional/e2e/pacframework/support/synthetic_game_fixture.py`, `tests/functional/e2e/pacframework/test_e2e_fw_audio.py`, `tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py`
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/ -v` + `poetry run python run_qa.py --preflight`
  - [x] **WP2: `CliAppDriver` + `UC-FW-012` (`FW-CLI`) + Complete `e2e_coverage.yaml`**
    - Use Case (status `draft` → `approved`) & Coverage: `docs/product/usecases/fw/UC-FW-012-developer-cli-workflows.md`, `docs/product/usecases/fw/e2e_coverage.yaml`
    - Support & Tests: `tests/functional/e2e/pacframework/conftest.py`, `tests/functional/e2e/pacframework/support/cli_driver.py`, `tests/functional/e2e/pacframework/test_e2e_fw_cli.py`
    - Gate: `poetry run pytest tests/functional/e2e/pacframework/ -v` + `poetry run python -m tools.ase_compliance e2e-coverage --context fw`
  - [x] **WP3: Full Quality Gate**
    - Verification: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tests/functional/e2e/pacframework/conftest.py` | Test Support | 84 | ~20 | Keep (~104 LOC) |
  | `tests/functional/e2e/pacframework/support/platform_driver.py` | Test Support | 0 (new) | ~120 | Keep |
  | `tests/functional/e2e/pacframework/support/cli_driver.py` | Test Support | 0 (new) | ~100 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_audio.py` | E2E Test | 0 (new) | ~110 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py` | E2E Test | 0 (new) | ~120 | Keep |
  | `tests/functional/e2e/pacframework/test_e2e_fw_cli.py` | E2E Test | 0 (new) | ~110 | Keep |
- **ADR Reference:** None required.

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/tests.md).

### 2. Implementation Checklist & Files Changed

#### Support & Test Changes
- [x] **WP1: `PlatformAppDriver`, Sandbox Overlays, `UC-FW-010` & `UC-FW-011`**
  - [NEW] [platform_driver.py](../../../../tests/functional/e2e/pacframework/support/platform_driver.py)
  - [MODIFY] [gameplay_driver.py](../../../../tests/functional/e2e/pacframework/support/gameplay_driver.py)
  - [MODIFY] [synthetic_game_fixture.py](../../../../tests/functional/e2e/pacframework/support/synthetic_game_fixture.py)
  - [NEW] [test_e2e_fw_audio.py](../../../../tests/functional/e2e/pacframework/test_e2e_fw_audio.py)
  - [NEW] [test_e2e_fw_savegame_and_i18n.py](../../../../tests/functional/e2e/pacframework/test_e2e_fw_savegame_and_i18n.py)
  - [MODIFY] [UC-FW-010-audio-mixing-crossfades-and-emitters.md](../../../product/usecases/fw/UC-FW-010-audio-mixing-crossfades-and-emitters.md) (`draft` → `approved`)
  - [MODIFY] [UC-FW-011-savegame-and-i18n-switching.md](../../../product/usecases/fw/UC-FW-011-savegame-and-i18n-switching.md) (`draft` → `approved`)
- [x] **WP2: `CliAppDriver`, `UC-FW-012` & Complete `e2e_coverage.yaml`**
  - [NEW] [cli_driver.py](../../../../tests/functional/e2e/pacframework/support/cli_driver.py)
  - [MODIFY] [conftest.py](../../../../tests/functional/e2e/pacframework/conftest.py)
  - [NEW] [test_e2e_fw_cli.py](../../../../tests/functional/e2e/pacframework/test_e2e_fw_cli.py)
  - [MODIFY] [UC-FW-012-developer-cli-workflows.md](../../../product/usecases/fw/UC-FW-012-developer-cli-workflows.md) (`draft` → `approved`)
  - [MODIFY] [e2e_coverage.yaml](../../../product/usecases/fw/e2e_coverage.yaml) (100% `fw` spec coverage across all 12 `FW-*` docs; 0 uncovered)

### 3. Execution Log / Notes
- **WP1:** Implemented composable `PlatformAppDriver` (`gameplay_driver.platform`) with savegame slot persistence, Ink variable access, runtime i18n language switching/fallback, and `HeadlessAudioDriver` telemetry (bus mixing, mute, crossfades, positional emitter attenuation/pan, and voice ducking). Added `add_audio_to_sandbox` and `add_i18n_to_sandbox` overlays plus isolated sandbox `save_directory` in `synthetic_game_fixture.py`. Implemented `UC-FW-010` (`test_e2e_fw_audio.py`) and `UC-FW-011` (`test_e2e_fw_savegame_and_i18n.py`) and approved both UC docs. Passed all framework E2E tests (14/14) and `run_qa.py --preflight` (8/8 checks, 21.58s). Committed as `78b160e5`.
- **WP2:** Implemented `CliAppDriver` wrapping `click.testing.CliRunner` and `paccli.main.cli`, registered `cli_driver` fixture in `conftest.py`, implemented `UC-FW-012` (`test_e2e_fw_cli.py`) covering `pac info`, `pac schema export` (JSON/YAML), `pac preview`, and `pac sprite build` plus boundary error cases, and approved `UC-FW-012`. Registered all remaining constraints for `FW-AUDIO`, `FW-SAVEGAME`, `FW-I18N`, `FW-CLI`, and `skipped` dispositions for `FW-LPC-CLI` (deferred to `TASK-249`) in `docs/product/usecases/fw/e2e_coverage.yaml`. Verified `e2e-coverage --context fw` (0 errors, 0 uncovered across all 12 `FW-*` specs) and `run_qa.py --preflight` (8/8 checks, 20.25s). Committed as `d55df1d3`.
- **WP3:** Ran full project QA suite (`poetry run python run_qa.py`): 15/15 checks passed in 96.89s.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Framework E2E Suite:** `poetry run pytest tests/functional/e2e/pacframework/ -v` -> All 16 tests passed
- [x] **Framework E2E Coverage SSOT:** `poetry run python -m tools.ase_compliance e2e-coverage --context fw` -> 0 errors, 0 uncovered across all 12 `FW-*` specs
- [x] **Full QA Suite (Ruff, Pyright, Compliance, Pytest):** `poetry run python run_qa.py` -> All 15 checks passed (96.89s)

### 2. Compliance Check
- [x] Layer boundaries are respected (`docs/` and `tests/` only; `CDE-FW-E2E-001` passes with 0 violations).
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (96.89s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.33s)
  [PASS]  Ruff Lint Check (Framework) (0.28s)
  [PASS]  Pyright Type Check (Framework) (34.28s)
  [PASS]  ASE Static Compliance Check (30.65s)
  [PASS]  Pytest Functional (Framework) (53.27s)
  [PASS]  Pytest E2E (Scene Designer) (8.52s)
  [PASS]  Pytest E2E (Framework) (32.88s)
  [PASS]  Pytest Tools (32.33s)
  [PASS]  Pytest Repository Scripts (15.16s)
  [PASS]  Pytest Agent Skills (61.56s)
  [PASS]  Ruff Format Check (Demo Game) (0.26s)
  [PASS]  Ruff Lint Check (Demo Game) (0.26s)
  [PASS]  Pyright Type Check (Demo Game) (6.86s)
  [PASS]  Pytest Functional (Demo Game) (16.33s)
  [PASS]  Pytest Compliance (Demo Game) (11.50s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 8 user turns / 78 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (3 user turns) | Impl: 182 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 109 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 199
- **Top Tools:** `read_file`: 67 (33.7%), `edit_file`: 36 (18.1%), `call_mcp_tool`: 30 (15.1%), `update_focus`: 26 (13.1%), `run_command`: 23 (11.6%)
- **Code Churn:** +922 / -325 lines (Net: +597, Total: 1247 across 16 files)
- **Read-to-Write Ratio:** 3.20 | **AST-to-View Ratio:** 0.45 | **Targeted Inspection Ratio:** 0.48

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `e2e_coverage.yaml` (4 views): `c:/ieu/projects/pointAndClick/docs/product/usecases/fw/e2e_coverage.yaml`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'e2e_coverage.yaml'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (109 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-293-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

