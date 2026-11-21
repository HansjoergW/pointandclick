---
id: TASK-264
title: Resolve Open DSN-PREVIEW-RUNNER and DSN-PROJECT-IO Specs
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-264: Resolve open features and constraints in DSN-PREVIEW-RUNNER.md and DSN-PROJECT-IO.md across three triage groups (status/marker sync, missing tests, and unimplemented items)."
tags: [task, feature_implementation, specs, pacdesigner, preview-runner, project-io]
---

# TASK-264: Resolve Open DSN-PREVIEW-RUNNER and DSN-PROJECT-IO Specs

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-PREVIEW-RUNNER.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PREVIEW-RUNNER.md), [DSN-PROJECT-IO.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PROJECT-IO.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3e182117-239f-45d3-b255-c7ea872e237e`
  - **Implementation Conversation ID:** `3e182117-239f-45d3-b255-c7ea872e237e`
  - **Retrospective Conversation ID:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-264-preparation-logs.zip](./TASK-264-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-264-logs.zip](./TASK-264-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-264-retro-logs.zip](./TASK-264-retro-logs.zip) (Optional)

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
Resolve all remaining non-`IMPLEMENTED` or untested features and constraints in `DSN-PREVIEW-RUNNER.md` and `DSN-PROJECT-IO.md`. Items are triaged into three groups:
1. **Group 1 — Implemented & Tested (Status/Marker Sync Only):** Features/constraints already implemented and covered by existing tests, where only the spec status (`DEFINED`/`DRAFT` -> `IMPLEMENTED`) and/or `@pytest.mark.spec(...)` test markers need to be synchronized.
2. **Group 2 — Presumably Implemented, Missing Tests:** Features/constraints already implemented in code without dedicated test coverage; tests with `@pytest.mark.spec(...)` markers must be written and status updated.
3. **Group 3 — Not Yet Implemented (Needs Clarification Before Review):** Features/constraints not yet implemented; each item must be reviewed with the user to confirm whether it is still desired and whether its specification/definition is still accurate before implementation.

### 2. Triage Groups & Acceptance Criteria

#### Group 1: Implemented & Tested (Status & Marker Sync Only)
- [ ] None identified yet (none of the open IDs currently have `@pytest.mark.spec(...)` markers in `tests/`; any item discovered during WP1 to already have full test coverage will have markers added and status updated to `IMPLEMENTED` / `Tested: true`).

#### Group 2: Presumably Implemented, Missing Tests
- [ ] **`F-DSN-PREVIEW-RUNNER-003` / `F-DSN-PREVIEW-RUNNER-003-C-001`**: `disable_menu` is implemented in `PreviewConfigModel`, `RunConfigurationDialog`, `PreviewStateBuilder`, and `SubprocessPreviewRunner`. Add unit/integration tests with `@pytest.mark.spec(...)` markers and update status to `IMPLEMENTED`.
- [ ] **`F-DSN-PROJECT-IO-004` / `F-DSN-PROJECT-IO-004-C-003`**: `WindowStateModel`, `PaneVisibilityModel`, and `WorkspaceCoordinator` (`saveGeometry`, `splitter_sizes`) are implemented. Add tests verifying global geometry/splitter/pane persistence without per-scene layout jumping, add `@pytest.mark.spec(...)` markers, and update status to `IMPLEMENTED`.
- [ ] **`F-DSN-PROJECT-IO-005` / `F-DSN-PROJECT-IO-005-C-004`, `C-005`**: `SceneEditorConfigModel`, `GuidesConfigModel`, `CameraConfigModel`, and `WorkspaceCoordinator` persistence are implemented. Add tests for missing/renamed entity handling (`C-004`) and auto-persistence to `.pac/scenes/<scene_id>.json` (`C-005`), add `@pytest.mark.spec(...)` markers, and update status to `IMPLEMENTED`.
- [ ] **`F-DSN-PROJECT-IO-006` / `F-DSN-PROJECT-IO-006-C-004`, `C-008`**: `StagingManager` and `WorkspaceCoordinator` staging/cleanup and shutdown are implemented. Add tests for `.pac/staging/` auto-staging/cleanup (`C-004`) and graceful preview subprocess termination (`C-008`), add `@pytest.mark.spec(...)` markers, and update status to `IMPLEMENTED`.

#### Group 3: Not Yet Implemented (Needs Implementation + Tests)
- [ ] **`F-DSN-PREVIEW-RUNNER-005-C-003`**: Preview configuration settings persist per scene across editor sessions.
- [ ] **`F-DSN-PROJECT-IO-002-C-003`**: Saved YAML strictly validates against engine JSON schema `scene.schema.json` without errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `SceneEditorConfigModel` (`src/pacdesigner/state/workspace_models.py`): Add optional `preview_config: dict[str, Any] | None = None` (storing `entrance_id`, `custom_x`, `custom_y`, `disable_menu`) persisted in `.pac/scenes/<scene_id>.json` (`F-DSN-PREVIEW-RUNNER-005-C-003`).
- **Interface & API Changes:**
  - `PreviewActionsCoordinator` (`src/pacdesigner/app/preview_actions_coordinator.py`): Load initial `PreviewConfigModel` from `WorkspaceCoordinator` / `SceneEditorConfigModel` when opening or running preview for a scene, and persist updated `PreviewConfigModel` back to `SceneEditorConfigModel` when `RunConfigurationDialog` is accepted (`F-DSN-PREVIEW-RUNNER-005-C-003`).
  - `DocumentContext.save()` (`src/pacdesigner/state/document_context.py`): Validate serialized scene data against `data/schemas/scene.schema.json` using `jsonschema` before writing YAML to disk; raise `ValueError` with schema details on validation failure (`F-DSN-PROJECT-IO-002-C-003`).
- **Design Decisions & Patterns:**
  - Reuse `.pac/scenes/<scene_id>.json` via `SceneEditorConfigModel` for per-scene preview settings rather than introducing a separate config file.
  - Reuse `data/schemas/scene.schema.json` as the single source of truth for YAML save validation.
- **Target Files & Work Packages:**
  - **WP1: Group 1 & Group 2 (Status/Marker Sync & Missing Tests)**
    - Source: None (already implemented)
    - Tests: `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`, `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py`, `tests/functional/unit/pacdesigner/state/test_staging_manager.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Group 3A — Per-Scene Preview Config Persistence (`F-DSN-PREVIEW-RUNNER-005-C-003`)**
    - Source: `src/pacdesigner/state/workspace_models.py`, `src/pacdesigner/app/preview_actions_coordinator.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_preview_actions_coordinator.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Group 3B — YAML Schema Validation on Save (`F-DSN-PROJECT-IO-002-C-003`)**
    - Source: `src/pacdesigner/state/document_context.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_document_context.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Spec Status & Marker Verification + Full Quality Gate**
    - Verification: Verify all targeted spec statuses are updated to `IMPLEMENTED` (`Tested: true`), all `@pytest.mark.spec(...)` markers exist, populate the Spec Verification Table in Section III QA, and run `poetry run python run_qa.py`.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/workspace_models.py` | Source | 178 | +25 | Keep |
  | `src/pacdesigner/app/preview_actions_coordinator.py` | Source | 157 | +30 | Keep |
  | `src/pacdesigner/state/document_context.py` | Source | 400 | +20 | Keep |
  | `tests/functional/unit/pacdesigner/state/test_document_context.py` | Test | 208 | +25 | Keep |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 167 | +40 | Keep |

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] TBD

#### Test Code Changes (New & Modified Tests)
- [ ] TBD

### 3. Execution Log / Notes
- Drafted with 3 triage groups for `DSN-PREVIEW-RUNNER.md` and `DSN-PROJECT-IO.md`. Ready for Group 3 clarification.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] All targeted spec statuses updated to `IMPLEMENTED` (`Tested: true`) with matching `@pytest.mark.spec(...)` markers.

### 3. Spec Status & Test Marker Verification
| Spec ID | Group | Doc Status | Tested | Test File & `@pytest.mark.spec` Verified |
| :--- | :--- | :--- | :--- | :--- |
| `F-DSN-PREVIEW-RUNNER-003` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py::test_runner_launch_with_disable_menu` |
| `F-DSN-PREVIEW-RUNNER-003-C-001` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py::test_runner_launch_with_disable_menu` |
| `F-DSN-PREVIEW-RUNNER-005-C-003` | Group 3A | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_preview_actions_coordinator.py::test_preview_config_persists_per_scene` |
| `F-DSN-PROJECT-IO-002-C-003` | Group 3B | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/state/test_document_context.py::test_save_validates_against_scene_schema` |
| `F-DSN-PROJECT-IO-004` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_restore_workspace_state` |
| `F-DSN-PROJECT-IO-004-C-003` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_restore_workspace_state` |
| `F-DSN-PROJECT-IO-005` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_scene_settings_persist_and_restore` |
| `F-DSN-PROJECT-IO-005-C-004` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_scene_settings_persist_and_restore` |
| `F-DSN-PROJECT-IO-005-C-005` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_scene_settings_persist_and_restore` |
| `F-DSN-PROJECT-IO-006` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_shutdown_lifecycle` |
| `F-DSN-PROJECT-IO-006-C-004` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/state/test_staging_manager.py::test_stage_scene_and_clean` |
| `F-DSN-PROJECT-IO-006-C-008` | Group 2 | `IMPLEMENTED` | `true` | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py::test_shutdown_lifecycle` |

### 4. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 13 user turns / 92 agent steps
- **Phases (Tools & Turns):** Prep: 48 tools (11 user turns) | Impl: 95 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 12 calls (before first code edit) | Prep Orient: 48 calls
- **Total Tool Invocations:** 143
- **Top Tools:** `run_command`: 65 (45.5%), `edit_file`: 53 (37.1%), `read_file`: 23 (16.1%), `write_file`: 2 (1.4%)
- **Code Churn:** +512 / -325 lines (Net: +187, Total: 837 across 13 files)
- **Read-to-Write Ratio:** 1.90 | **AST-to-View Ratio:** 0.22 | **Targeted Inspection Ratio:** 0.26

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (8 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (23 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-264-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
