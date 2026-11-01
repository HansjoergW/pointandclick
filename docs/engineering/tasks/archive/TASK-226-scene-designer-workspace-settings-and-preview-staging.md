---
id: TASK-226
title: "Scene Designer Workspace Settings, Per-Scene Configuration, and Preview Staging"
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-226: Implement .pac workspace management, per-scene configuration persistence, transient preview staging, and external file watching."
tags: [task, feature_implementation, designer, workspace, scene_settings, staging, preview, pacdesigner]
---

# TASK-226: Scene Designer Workspace Settings, Per-Scene Configuration, and Preview Staging

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/specs/dsn/DSN-PROJECT-IO.md](../../../product/specs/dsn/DSN-PROJECT-IO.md) (`F-DSN-PROJECT-IO-004`, `F-DSN-PROJECT-IO-005`, `F-DSN-PROJECT-IO-006`)
  - SpecSession: [SPEC-SESSION-011](../../specs/archive/SPEC-SESSION-011-designer-session-persistence-project-state-and-staging.md)
  - Architecture Subsystem: [docs/product/architecture/subsystems/scene_designer_workspace_and_config.md](../../../product/architecture/subsystems/scene_designer_workspace_and_config.md)
  - ADR: [ADR-009: Standalone PySide6 Scene Editor Architecture](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `dc51d304-128f-40ae-aaff-8c6f7cec2568`
  - **Implementation Conversation ID:** `4849e09a-d434-4c5d-b4fa-2331efdd8e14`
  - **Retrospective Conversation ID:** `4849e09a-d434-4c5d-b4fa-2331efdd8e14`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-226-preparation-logs.zip](./TASK-226-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-226-logs.zip](./TASK-226-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-226-retro-logs.zip](./TASK-226-retro-logs.zip) (Optional)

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

### 1. Goal
When opening or closing `pacdesigner`, user adjustments to IDE window geometry, pane layout, active scenes, canvas camera, guides, and preview flags currently reset. Furthermore, running the preview runner currently risks overwriting real scene YAML files or testing stale data.
The goal of this task is to implement the complete workspace and scene settings persistence architecture under `.pac/` (including `workspace.json`, `scenes/<scene_id>.json`, and transient `staging/`), support uncommitted preview runs via shadow files, prompt on dirty scene switching, auto-save scene viewport/guides on scene switch, auto-open last scene on startup with missing-file fallback, terminate active preview subprocesses cleanly on shutdown, and detect external file modifications via `QFileSystemWatcher`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Workspace Settings Persistence (`F-DSN-PROJECT-IO-004`):**
  - Creates `<project_root>/.pac/workspace.json` and automatically generates `<project_root>/.pac/.gitignore`.
  - Saves and restores window geometry, maximized state, and splitter positions.
  - Remembers and restores the last opened scene and tracks a list of recent scenes.
  - Automatically loads the last accessed scene into the canvas on application startup; falls back gracefully to a blank canvas with a banner warning if the file was deleted/moved.
  - Major pane visibility states (Hierarchy, Inspector, Canvas) persist globally and do not jump when switching scenes.
- [ ] **Per-Scene Configuration (`F-DSN-PROJECT-IO-005`):**
  - Saves and restores scene-specific canvas camera zoom factor and center coordinates in `.pac/scenes/<scene_id>.json`.
  - Saves and restores selective guide layer visibility toggles (walkboxes, hotspots, actors, perspective lines, exits).
  - Saves and restores scene-specific grid spacing and snap-to-grid toggle.
  - Automatically persists scene viewport, guide layer visibility, and grid settings to `.pac/scenes/<scene_id>.json` upon scene switch or application exit.
  - Gracefully discards orphaned or renamed entity references (e.g. deleted entrance) with non-blocking logging.
- [ ] **Scene Staging & Transient Preview Runner (`F-DSN-PROJECT-IO-006`):**
  - In-memory modifications in `DocumentContext` remain dirty and never alter production scene YAMLs until explicit Save (`Ctrl+S`).
  - Preview runner creates `.pac/staging/<scene_id>.staged.yaml` and copies uncommitted assets into `.pac/staging/assets/` when dirty modifications exist.
  - Automatically cleans up staging artifacts upon explicit save, scene switch, or clean application shutdown.
  - Terminates active preview subprocesses gracefully when closing the designer or switching scenes before staging files are deleted.
  - `QUndoStack` is strictly session-only and clears upon scene close or save.
  - Prompts with a 3-option confirmation dialog (`Save`, `Don't Save`, `Cancel`) when switching scenes with dirty changes.
  - Integrates `QFileSystemWatcher` to detect external file modifications on disk and prompt the user to `Reload from disk` or `Keep in-memory version`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Models (`pacdesigner.state.workspace_models`):**
  - `WorkspaceConfigModel`: version, project_root, last_opened_scene, recent_scenes, window layout, preview defaults.
  - `SceneEditorConfigModel`: version, scene_id, camera (center_x, center_y, zoom), guides (visibility flags, grid), preview overrides, tree state.
- **Subsystem Architecture:**
  - `WorkspaceManager` (`src/pacdesigner/state/workspace_manager.py`): Handles load/save of `.pac/workspace.json` and `.pac/.gitignore`.
  - `SceneSettingsManager` (`src/pacdesigner/state/scene_settings_manager.py`): Handles load/save of `.pac/scenes/<scene_id>.json` and merges with canvas/guide state.
  - `StagingManager` (`src/pacdesigner/state/staging_manager.py`): Manages serialization to `.pac/staging/<scene_id>.staged.yaml` and asset copying.
  - `DiskChangeWatcher` (`src/pacdesigner/state/disk_watcher.py`): Wraps `QFileSystemWatcher` for active document path.
  - Integration in `MainWindow` / `DocumentContext` / `PreviewActionsCoordinator`: Connects UI triggers, startup restoration, and preview subprocess termination.
- **Decomposition & Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  - `src/pacdesigner/app/main_window.py` is currently at **355 LOC** (approaching the 400 LOC ceiling).
  - **Upfront Decomposition:** Do NOT inject broad I/O, watcher, and staging methods into `main_window.py`. Instead, create a dedicated coordinator `src/pacdesigner/app/workspace_coordinator.py` to handle workspace load/restore, startup scene open, subprocess lifecycle, and scene switch confirmation dialogs, keeping `main_window.py` slim.
- **Target Files & Work Packages:**
  - **WP1: Workspace & Scene Settings Models & Managers**
    - Source: `src/pacdesigner/state/workspace_models.py`, `src/pacdesigner/state/workspace_manager.py`, `src/pacdesigner/state/scene_settings_manager.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_workspace_manager.py`, `tests/functional/unit/pacdesigner/state/test_scene_settings_manager.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> commit
  - **WP2: Staging Manager, Asset Mirroring, and Disk Watcher**
    - Source: `src/pacdesigner/state/staging_manager.py`, `src/pacdesigner/state/disk_watcher.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_staging_manager.py`, `tests/functional/unit/pacdesigner/state/test_disk_watcher.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> commit
  - **WP3: Workspace Coordinator & UI Integration (MainWindow, Canvas, Preview Runner)**
    - Source: `src/pacdesigner/app/workspace_coordinator.py`, `src/pacdesigner/app/main_window.py`, `src/pacdesigner/app/preview_actions_coordinator.py`
    - Tests: `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`, `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> commit
  - **WP4: Full Quality Gate & Compliance Traceability**
    - Verification: `poetry run pytest -m spec_compliance` and full `poetry run python run_qa.py`

#### Module Size Pre-Flight Check Table
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/state/workspace_models.py` | Source | 0 (New) | ~80 | New focused data models |
| `src/pacdesigner/state/workspace_manager.py` | Source | 0 (New) | ~130 | New manager |
| `src/pacdesigner/state/scene_settings_manager.py` | Source | 0 (New) | ~140 | New manager |
| `src/pacdesigner/state/staging_manager.py` | Source | 0 (New) | ~120 | New manager |
| `src/pacdesigner/state/disk_watcher.py` | Source | 0 (New) | ~70 | New manager |
| `src/pacdesigner/app/workspace_coordinator.py` | Source | 0 (New) | ~140 | Decomposed coordinator |
| `src/pacdesigner/app/main_window.py` | Source | 355 | +20 | Delegate to coordinator; prevent exceeding 400 LOC |
| `src/pacdesigner/app/preview_actions_coordinator.py`| Source | 134 | +25 | Keep (<200 LOC) |
| `tests/functional/unit/pacdesigner/state/test_workspace_manager.py` | Test | 0 (New) | ~120 | New unit test |
| `tests/functional/unit/pacdesigner/state/test_scene_settings_manager.py` | Test | 0 (New) | ~130 | New unit test |
| `tests/functional/unit/pacdesigner/state/test_staging_manager.py` | Test | 0 (New) | ~110 | New unit test |
| `tests/functional/unit/pacdesigner/state/test_disk_watcher.py` | Test | 0 (New) | ~80 | New unit test |
| `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 0 (New) | ~130 | New unit test |
| `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py` | Test | 0 (New) | ~150 | New E2E test |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///path/to/guidelines).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Workspace & Scene Settings**
  - [NEW] `src/pacdesigner/state/workspace_models.py`
  - [NEW] `src/pacdesigner/state/workspace_manager.py`
  - [NEW] `src/pacdesigner/state/scene_settings_manager.py`
  - [x] `src/pacdesigner/state/staging_manager.py`
  - [x] `src/pacdesigner/state/disk_watcher.py`
  - [x] `src/pacdesigner/app/workspace_coordinator.py`
  - [x] `src/pacdesigner/app/main_window.py`
  - [x] `src/pacdesigner/app/preview_actions_coordinator.py`

#### Test Code Changes
- [x] **Unit Tests**
  - [x] `tests/functional/unit/pacdesigner/state/test_workspace_manager.py`
  - [x] `tests/functional/unit/pacdesigner/state/test_scene_settings_manager.py`
  - [x] `tests/functional/unit/pacdesigner/state/test_staging_manager.py`
  - [x] `tests/functional/unit/pacdesigner/state/test_disk_watcher.py`
  - [x] `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`
- [x] **E2E Tests**
  - [x] `tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `WorkspaceConfigModel`, `SceneEditorConfigModel`, `WorkspaceManager`, and `SceneSettingsManager`. Verified with 6 unit tests in `test_workspace_manager.py` and `test_scene_settings_manager.py`. Preflight static check passed cleanly.
- **WP2 Completed:** Implemented `StagingManager` and `DiskChangeWatcher`. Verified with 6 unit tests in `test_staging_manager.py` and `test_disk_watcher.py`. Preflight static check passed cleanly.
- **WP3 Completed:** Implemented `WorkspaceCoordinator`, integrated with `MainWindow`, `CanvasPaneWidget`, and `PreviewActionsCoordinator`. Added unit tests in `test_workspace_coordinator.py` and E2E test in `test_workspace_lifecycle_e2e.py`. Preflight static check passed cleanly.
- **WP4 Completed:** Executed full Quality Gate (`poetry run python run_qa.py`). Synchronized module map, codebase index, test index, and docstring cache. 100% checks passed across framework, demo game, compliance, and E2E suites.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/state/ tests/functional/unit/pacdesigner/app/`
- [x] **E2E Tests:** `poetry run pytest tests/functional/e2e/pacdesigner/test_workspace_lifecycle_e2e.py`
- [x] **Static Code Analysis & Compliance:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (138.10s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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
- **User Turns / Agent Steps:** 6 user turns / 289 agent steps
- **Phases (Tools & Turns):** Prep: 12 tools (2 user turns) | Impl: 258 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 31 calls (before first code edit) | Prep Orient: 12 calls
- **Total Tool Invocations:** 270
- **Top Tools:** `run_command`: 172 (63.7%), `edit_file`: 44 (16.3%), `manage_task`: 20 (7.4%), `read_file`: 18 (6.7%), `write_file`: 16 (5.9%)
- **Code Churn:** +1283 / -314 lines (Net: +969, Total: 1597 across 17 files)
- **Read-to-Write Ratio:** 0.50 | **AST-to-View Ratio:** 2.00 | **Targeted Inspection Ratio:** 2.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (31 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (5 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (14 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (18 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Third-Party Keyword Exception Whitelisting:** Standard library and third-party functions with C-extensions or variable positional bindings (such as `base64.b64encode`, `b64decode`, `shutil.rmtree`, and `dataclasses.asdict`) must be maintained in `pyproject.toml` under `[tool.compliance.keyword_only_calls]` to avoid blocking keyword-only compliance gates.
- **E2E Traceability and Pacing Standard:** E2E test scenarios in `tests/functional/e2e/pacdesigner/` must decorate test functions with `@pytest.mark.e2e` and `@pytest.mark.usecase(...)` and include structured `designer_driver.step(...)` calls to satisfy E2E guideline compliance.
- **Decomposed Workspace Coordination:** Offloading workspace I/O, preview staging, and external file watching into `WorkspaceCoordinator` kept `MainWindow` well below the 400 LOC ceiling (~325 LOC), proving the value of upfront decomposition.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-226-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
