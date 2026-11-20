---
id: TASK-261
title: Resolve Open DSN-CANVAS Spec Constraints
type: task
status: planned
task_type: BUG_FIX
description: "Task TASK-261: Implement and test all 10 remaining DEFINED constraints in DSN-CANVAS.md and promote them to IMPLEMENTED / Tested: true."
tags: [task, bug_fix, pacdesigner, canvas, specs]
---

# TASK-261: Resolve Open DSN-CANVAS Spec Constraints

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
  - Related Specs: [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3bcabd68-0911-4746-a5ce-661f127063bb`
  - **Implementation Conversation ID:** `58c8d6f1-81bf-4a07-afbe-6869ab01b26d`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-261-thoughts.md](../../../scratch/TASK-261-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-261-preparation-logs.zip](./TASK-261-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-261-logs.zip](./TASK-261-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-261-retro-logs.zip](./TASK-261-retro-logs.zip) (Optional)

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
Resolve, verify, and add/link tests for all 9 remaining `DEFINED` constraints in [DSN-CANVAS.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md), promoting each constraint to `IMPLEMENTED` and `Tested: true`.

### 2. Functional & Technical Acceptance Criteria

#### Group A: Implemented — Needs Test Coverage (`IMPLEMENTED`, `Tested: false` -> `true`)
- [ ] **`F-DSN-CANVAS-001-C-006`:** Scene projection from `DocumentContext` models to `CanvasElement` instances uses decoupled Strategy Registries (`DrawingProjectorRegistry`, `MovementTrajectoryRegistry`) without procedural `isinstance` branching in coordinators.
- [ ] **`F-DSN-CANVAS-004-C-002`:** Dragging bounding resize handles updates the dimensions of the hotspot in the inspector when the button is released.
- [ ] **`F-DSN-CANVAS-012-C-005`:** Horizontal radius handle is positioned at right apex of orbital ellipse, constrained to horizontal dragging and nudging adjusting `radius_x`.
- [ ] **`F-DSN-CANVAS-012-C-006`:** Vertical radius handle is positioned at bottom apex of orbital ellipse, constrained to vertical dragging and nudging adjusting `radius_y`.
- [ ] **`F-DSN-CANVAS-012-C-007`:** Manipulating any ellipse handle pushes an atomic `QUndoCommand` upon mouse release or keyboard nudge, preserving active handle selection across command recreation.
- [ ] **`F-DSN-CANVAS-012-C-009`:** Inward dragging or keyboard nudging of horizontal and vertical radius handles is clamped to a non-negative minimum threshold preventing radius inversion.
- [ ] **`F-DSN-CANVAS-013-C-005`:** Dropping the dragged handles commits new coordinates to the model, updating Inspector walk-to fields and pushing a single atomic `QUndoCommand`.

#### Group B: Needs Implementation & Tests (`DEFINED` -> `IMPLEMENTED`, `Tested: true`)
- [ ] **`F-DSN-CANVAS-008-C-006`:** Player character position defaults to scene `start_point` or selected entrance without rendering gizmos on `GamePane`:
  - Selecting an entrance renders the player sprite at the entrance position with the **correct perspective scale factor** (passing `scene_ground_y` to `set_spawn_point(...)`).
  - Deselecting an entrance (selecting the Player node or any other tree item) restores the player sprite back to `scene.player.start_point`.
  - Dragging/releasing an entrance crosshair keeps the player sprite preview at the updated entrance position (not jumping back to `start_point`) and updates the Entrance Inspector X/Y values immediately upon release.
- [ ] **`F-DSN-CANVAS-012-C-003`:** Vertical altitude handle is rendered above ground anchor only when entity defines a non-zero `y-offset` altitude.

- [ ] All 9 constraints are updated to `IMPLEMENTED` and `Tested: true` in `DSN-CANVAS.md` and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `SceneProjectionBuilder._sync_player_preview_for_selection`: pass `scene_ground_y` to `player_elem.set_spawn_point(...)` and restore `scene.player.start_point` when deselecting an entrance.
  - `EntranceDetailInspector`: add `refresh()` (`InspectorWidgetProtocol`) and connect `environment_changed` / `entrances_changed` signals to update X/Y fields on entrance drag/release.
  - `EllipseMovementGizmo.draw_edit_handles` & `on_mouse_press`: only render and hit-test `"altitude"` handle when `render_y_offset != 0.0`.
- **Design Decisions & Patterns:**
  - Reuse existing `InspectorWidgetProtocol` (`refresh()`) and `DocumentContext` signals (`environment_changed`, `entrances_changed`) for live Inspector synchronization.
  - Keep `EllipseMovementGizmo` handle visibility/hit-testing aligned with `render_y_offset != 0.0` so `"center"` is never shadowed by a hidden `"altitude"` handle.
- **Target Files & Work Packages:**
  - **WP1: Fix and Complete Implementation & Tests for `F-DSN-CANVAS-008-C-006`**
    - Scope: Fix `SceneProjectionBuilder._sync_player_preview_for_selection` (`scene_ground_y` scaling + restoring `start_point` on deselection) and `EntranceDetailInspector` live refresh on entrance drag/release, and add unit tests with `@pytest.mark.spec("F-DSN-CANVAS-008-C-006")` covering all three behaviors.
    - Source: `src/pacdesigner/canvaspane/projection_builder.py`, `src/pacdesigner/inspector/player/entrance_detail_inspector.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`, `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py`
  - **WP2: Fix and Complete Implementation & Tests for `F-DSN-CANVAS-012-C-003`**
    - Scope: Update `EllipseMovementGizmo.draw_edit_handles` and `on_mouse_press` so the vertical `"altitude"` handle is only rendered and hit-tested when `render_y_offset != 0.0`, and add unit tests with `@pytest.mark.spec("F-DSN-CANVAS-012-C-003")`.
    - Source: `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py`
    - Tests: `tests/functional/unit/pacdesigner/canvaspane/test_ellipse_movement_gizmo.py`
  - **WP3: Group A Test Coverage (`F-DSN-CANVAS-001-C-006`, `004-C-002`, `012-C-005/006/007/009`, `013-C-005`)**
    - Scope: Add/link unit tests with `@pytest.mark.spec(...)` markers for all Group A constraints.
  - **WP4: Final Audit of `DSN-CANVAS.md`**
    - Scope: Verify that all constraints in `DSN-CANVAS.md` are `IMPLEMENTED` and `Tested: true` and that corresponding tests exist in `tests/`.
  - **WP5: Full QA Gate**
    - Verification: `poetry run python run_qa.py` (all checks pass).
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/canvaspane/projection_builder.py` | Source | 338 | +20 | Keep (Green Zone) |
  | `src/pacdesigner/inspector/player/entrance_detail_inspector.py` | Source | 96 | +25 | Keep (Green Zone) |
  | `src/pacdesigner/canvaspane/ellipse_movement_gizmo.py` | Source | 267 | +15 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 389 | +45 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/inspector/player/test_entrance_detail_inspector.py` | Test | 45 | +35 | Keep (Green Zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/test_ellipse_movement_gizmo.py` | Test | 0 (New) | +60 | Keep (Green Zone) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] TBD

#### Test Code Changes (New & Modified Tests)
- [ ] TBD

### 3. Execution Log / Notes
- None

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# Copy and paste the terminal output of the successful test runs here
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 73 agent steps
- **Phases (Tools & Turns):** Prep: 10 tools (2 user turns) | Impl: 109 tools (5 user turns)
- **Orientation Overhead:** Impl Orient: 9 calls (before first code edit) | Prep Orient: 10 calls
- **Total Tool Invocations:** 119
- **Top Tools:** `run_command`: 62 (52.1%), `edit_file`: 41 (34.5%), `read_file`: 12 (10.1%), `write_file`: 4 (3.4%)
- **Code Churn:** +501 / -170 lines (Net: +331, Total: 671 across 9 files)
- **Read-to-Write Ratio:** 1.00 | **AST-to-View Ratio:** 1.17 | **Targeted Inspection Ratio:** 1.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (12 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-261-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
