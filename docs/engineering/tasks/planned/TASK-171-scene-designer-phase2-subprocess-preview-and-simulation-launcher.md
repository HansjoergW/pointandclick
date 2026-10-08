---
id: TASK-171
title: scene-designer-phase2-subprocess-preview-and-simulation-launcher
type: task
status: under_review
task_type: FEATURE_IMPLEMENTATION
description: "Implement Scene Designer Phase 2: Subprocess game preview runner, run configuration dialog, exit hotspot suppression, and state injection via SaveGameDataModel."
tags: [task, feature_implementation, scene-editor, pacdesigner, subprocess, preview, savegame, pyside6]
---

# TASK-171: Standalone Scene Designer Phase 2 — Subprocess Game Preview & Simulation Launcher

## metadata
- **Status:** UNDER_REVIEW
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-DSN2-scene-designer-phase2.md](../../../product/requirements/REQ-DSN2-scene-designer-phase2.md)
  - PRD: [docs/product/prd/scene-editor.md](../../../product/prd/scene-editor.md) (`PRD-EDT-006`, `PRD-EDT-007`)
  - ADR: [docs/product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md](../../../product/architecture/adr/ADR-009-scene-editor-pyside6-architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [docs/engineering/guidelines/code/test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
  - **Design & Thought Log:** [TASK-171-thoughts.md](../../../scratch/TASK-171-thoughts.md)
  - **Execution Logs Archive:** [TASK-171-logs.zip](./TASK-171-logs.zip)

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
Provide the standalone Scene Designer (`pacdesigner`) with a fail-safe, 1-click subprocess game preview runner and simulation configuration system. Authors can launch the active scene directly in the Python Arcade game engine (`F5`), suppress room exits to keep testing isolated, and inject custom simulation states (inventory items, narrative variables, player spawn position) by serializing configuration into a `SaveGameDataModel` payload.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Subprocess Lifecycle):** `SubprocessPreviewRunner` launches the engine as an asynchronous `QProcess`, emits lifecycle signals (`started`, `finished`, `error_occurred`), and guarantees graceful termination upon editor exit or stop.
- [ ] **AC-2 (Scene & Exit Isolation):** The engine CLI / preview runner supports `--isolate-scene`, which suppresses scene change transitions (`exit_to` / `change_scene`) with a visual/logged notification, keeping the player within the scene under test.
- [ ] **AC-3 (Menu Chrome Deactivation):** When launched with `--disable-menu`, in-game menu modals (e.g. `ESC` menu) are deactivated to streamline testing.
- [ ] **AC-4 (State Injection via SaveGame):** The preview runner serializes the desired simulation state into a temporary `SaveGameDataModel` JSON file, which the engine immediately restores upon bootstrapping.
- [ ] **AC-5 (Run Configuration Dialog):** A dedicated PySide6 modal `RunConfigurationDialog` allows designers to pick initial player spawn/entrance, toggle inventory items from `items.json`, define narrative Ink variables, and toggle isolation flags.
- [ ] **AC-6 (Editor Integration):** `MainWindow` provides a "Play / Preview" action (bound to `F5`), a "Stop" action, and a "Run Configuration..." action in the toolbar and `Run` menu.
- [ ] **AC-7 (Line Count & Decoupling Ceilings):** All created modules stay strictly $\le 400$ LOC, and `pacframework` maintains zero imports from `pacdesigner`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Create `pacdesigner.preview.models.PreviewConfigModel` (Pydantic model) storing:
    - `scene_id: str`
    - `entrance_id: str | None = None`
    - `spawn_position: tuple[float, float] | None = None`
    - `player_facing: str = "down"`
    - `inventory: list[str] = Field(default_factory=list)`
    - `narrative_variables: dict[str, Any] = Field(default_factory=dict)`
    - `isolate_scene: bool = True`
    - `disable_menu: bool = True`
- **Interface & Engine CLI Changes:**
  - Enhance `pacframework.cli` or provide a `pac preview` command:
    - `pac preview --project <path> --scene <scene_id> --state-file <path> [--isolate-scene] [--disable-menu]`
  - In `pacframework.presentation.coordinators.interaction_coordinator` (or action handler): check `isolate_scene` flag and skip publishing `SceneChangeRequestedEvent`.
- **Target Files & Work Packages:**
  - **WP1: Simulation State Serialization & Engine CLI Support**
    - Source: `src/pacdesigner/preview/models.py`, `src/pacdesigner/preview/state_builder.py`, `src/pacframework/cli/commands/preview.py`
    - Tests: `tests/functional/unit/pacdesigner/preview/test_state_builder.py`, `tests/functional/unit/pacframework/cli/test_preview_cmd.py`
  - **WP2: Subprocess Process Lifecycle Management**
    - Source: `src/pacdesigner/preview/subprocess_runner.py`
    - Tests: `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py`
  - **WP3: Run Configuration Dialog & UI Actions Coordinator**
    - Proactive LOC Decomposition: To keep `MainWindow` well below 300 LOC (currently 225 LOC), preview actions, toolbar buttons, and runner hooks are encapsulated in `pacdesigner.app.preview_actions_coordinator.PreviewActionsCoordinator`.
    - Source: `src/pacdesigner/preview/run_dialog.py`, `src/pacdesigner/app/preview_actions_coordinator.py`, `src/pacdesigner/app/main_window.py`
    - Tests: `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`, `tests/functional/unit/pacdesigner/app/test_preview_actions_coordinator.py`
  - **WP4: Exit Suppression & Engine Preview Hookup**
    - Proactive LOC Decomposition: `GameEnvironmentBuilder` is at 317 LOC. Isolation mode and preview bootstrapping options must be handled via a dedicated helper `src/pacframework/presentation/preview_bootstrap.py` or configured cleanly via builder options without pushing `environment_builder.py` past 380 LOC.
    - Source: `src/pacframework/presentation/preview_bootstrap.py`, `src/pacframework/presentation/coordinators/interaction_coordinator.py`
    - Tests: `tests/functional/unit/pacframework/presentation/test_interaction_isolation.py`
  - **WP5: Verification & Quality Gate**
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Preview Models & State Builder**
  - [NEW] `src/pacdesigner/preview/models.py`
  - [NEW] `src/pacdesigner/preview/state_builder.py`
- [ ] **Component: Subprocess Runner**
  - [NEW] `src/pacdesigner/preview/subprocess_runner.py`
- [ ] **Component: Run Configuration Dialog & Actions Coordinator**
  - [NEW] `src/pacdesigner/preview/run_dialog.py`
  - [NEW] `src/pacdesigner/app/preview_actions_coordinator.py`
  - [MODIFY] `src/pacdesigner/app/main_window.py`
- [ ] **Component: Engine CLI Preview Command & Isolation**
  - [NEW] `src/pacframework/cli/commands/preview.py`
  - [NEW] `src/pacframework/presentation/preview_bootstrap.py`
  - [MODIFY] `src/pacframework/cli/main.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`

#### Test Code Changes
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/preview/test_state_builder.py`
  - [NEW] `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py`
  - [NEW] `tests/functional/unit/pacdesigner/preview/test_run_dialog.py`
  - [NEW] `tests/functional/unit/pacdesigner/app/test_preview_actions_coordinator.py`
  - [NEW] `tests/functional/unit/pacframework/cli/test_preview_cmd.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/test_interaction_isolation.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/`
- [ ] **Full Static & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (`pacframework` does NOT import `pacdesigner`).
- [ ] Module size limits enforced ($\le 400$ LOC).
- [ ] Test coverage meets threshold (90%+).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-171-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
