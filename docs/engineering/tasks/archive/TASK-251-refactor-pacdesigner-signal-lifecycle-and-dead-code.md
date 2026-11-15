---
id: TASK-251
title: Refactor PacDesigner Signal Lifecycle, Lateral Imports, and Dead Code
type: task
status: COMPLETED
task_type: REFACTORING
description: "Task TASK-251: Address Priority 2 items from pacdesigner_architecture_review.md: replace lambda signal connections with bound slots, break lateral UI imports and method-local cycles, and clean up dead code."
tags: [task, refactoring, pacdesigner, pyside6, signals, architecture]
---

# TASK-251: Refactor PacDesigner Signal Lifecycle, Lateral Imports, and Dead Code

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Review Report: [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md) (Section 2.2, Section 3, Section 5.3, Section 5.4, Priority 2)
  - ADR: [ADR-014-canvas-projection-strategy-registries.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-014-canvas-projection-strategy-registries.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `dba98003-0017-4320-bd1c-eac4e8f6d0ca`
  - **Implementation Conversation ID:** `dba98003-0017-4320-bd1c-eac4e8f6d0ca`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-251-preparation-logs.zip](./TASK-251-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-251-logs.zip](./TASK-251-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-251-retro-logs.zip](./TASK-251-retro-logs.zip) (Optional)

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
Improve PySide6 memory lifecycle hygiene, package decoupling, and codebase cleanliness in `src/pacdesigner/` by addressing Priority 2 of [pacdesigner_architecture_review.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/pacdesigner_architecture_review.md):
1. Replace `lambda` signal connections to `DocumentContext` in short-lived inspector widgets with bound `@Slot` methods so Qt auto-disconnects them on `deleteLater()`.
2. Break lateral UI imports (`hierarchy` -> `inspector.dialogs`) by extracting shared asset pickers into `pacdesigner.dialogs`, and eliminate method-local import cycles in `canvaspane/registries/`.
3. Remove dead `trajectories.py`, register `MovingImageDrawingModel`, and implement `FallbackBoundingBoxDrawable` per `ADR-014`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Short-lived inspector widgets (`HotspotInspector`, `WalkboxInspector`, `PatrolMovementSection`, `EmbeddedHotspotSection`, `DrawingVisualSection`, `DrawingPerspectiveSection`) connect bound `@Slot` methods instead of `lambda` closures to `DocumentContext` signals.
- [ ] Shared asset pickers (`ScopedAssetPicker`, `SpriteSheetPicker`, `AudioPreviewPicker`) reside in `src/pacdesigner/dialogs/` and `pacdesigner.hierarchy` has zero imports from `pacdesigner.inspector`.
- [ ] `canvaspane/registries/` has an acyclic module-level import graph without method-local imports in `register_default_canvas_projectors()`.
- [ ] `src/pacdesigner/canvaspane/trajectories.py`, `src/pacdesigner/inspector/registry/entity_section_registry.py`, and their orphaned unit tests are removed.
- [ ] `MovingImageDrawingModel` is registered in `register_default_canvas_projectors()`, and `FallbackBoundingBoxDrawable` is returned for unregistered drawing types per `ADR-014`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - New shared package `src/pacdesigner/dialogs/` hosting `ScopedAssetPicker`, `SpriteSheetPicker`, `AudioPreviewPicker` (moved via `refactor-symbol`).
  - `FallbackBoundingBoxDrawable` in `src/pacdesigner/canvaspane/drawing/fallback_drawing.py`.
- **Design Decisions & Patterns:**
  - Bound `@Slot` methods on `QWidget` subclasses for automatic Qt disconnection on `deleteLater()`.
  - `EntityInspectorSectionRegistry` (`src/pacdesigner/inspector/registry/entity_section_registry.py`) is unused dead code and will be removed along with its package/tests.
  - `FallbackBoundingBoxDrawable` will be implemented as a `BaseDrawable` subclass rendering a dashed/colored bounding box with a type label.
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Replace Lambda Signal Connections with Bound Slots**
    - Source:
      - `src/pacdesigner/inspector/hotspot_inspector.py`
      - `src/pacdesigner/inspector/walkbox_inspector.py`
      - `src/pacdesigner/inspector/movement/patrol_section.py`
      - `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`
      - `src/pacdesigner/inspector/drawing_visual_section.py`
      - `src/pacdesigner/inspector/drawing_perspective_section.py`
    - Tests (`deleteLater()` + `qapp.processEvents()` + signal emission):
      - `tests/functional/unit/pacdesigner/inspector/test_hotspot_inspector.py`
      - `tests/functional/unit/pacdesigner/inspector/test_walkbox_inspector.py`
      - `tests/functional/unit/pacdesigner/inspector/movement/test_patrol_section.py`
      - `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py`
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_perspective_section.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Break Lateral UI Imports & Registry Cycles**
    - Source:
      - `src/pacdesigner/dialogs/` (extracted from `src/pacdesigner/inspector/dialogs/`)
      - `src/pacdesigner/hierarchy/add_drawing_dialog.py`
      - `src/pacdesigner/canvaspane/registries/registries.py`
      - `src/pacdesigner/canvaspane/registries/drawing_strategies.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/dialogs/` (moved from `tests/functional/unit/pacdesigner/inspector/dialogs/` per `CDE-TST-001`)
      - `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py` (import-hygiene / cycle check)
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Dead Code Removal & `ADR-014` Fallback**
    - Source:
      - `src/pacdesigner/canvaspane/trajectories.py` (DELETE)
      - `src/pacdesigner/inspector/registry/entity_section_registry.py` (DELETE)
      - `src/pacdesigner/canvaspane/drawing/fallback_drawing.py` (NEW)
      - `src/pacdesigner/canvaspane/registries/registries.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/canvaspane/test_trajectories.py` (DELETE)
      - `tests/functional/unit/pacdesigner/canvaspane/drawing/test_fallback_drawing.py` (NEW)
      - `tests/functional/unit/pacdesigner/canvaspane/registries/test_registries.py`
    - Gate: `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacdesigner/inspector/hotspot_inspector.py` | Source | 130 | +5 | Keep |
  | `src/pacdesigner/inspector/walkbox_inspector.py` | Source | 65 | +5 | Keep |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 82 | +5 | Keep |
  | `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` | Source | 91 | +5 | Keep |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 273 | +5 | Keep |
  | `src/pacdesigner/inspector/drawing_perspective_section.py` | Source | 144 | +5 | Keep |
  | `src/pacdesigner/hierarchy/add_drawing_dialog.py` | Source | 112 | +2 | Keep |
  | `src/pacdesigner/canvaspane/registries/registries.py` | Source | 173 | +15 | Keep |
  | `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 198 | +5 | Keep |
- **ADR Reference:** [ADR-014-canvas-projection-strategy-registries.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/adr/ADR-014-canvas-projection-strategy-registries.md)

---

## II. HOW (Implementation Log)
### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
#### Source Code Changes
- [ ] Pending

#### Test Code Changes (New & Modified Tests)
- [ ] Pending

### 3. Execution Log / Notes
[To be populated during implementation]

---

## III. QA (Validation & Quality Gate)
### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/` (271 passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Pyright `src/pacdesigner`: 0 errors; `pacdesigner` unit & E2E suites: all passed; 3 pre-existing unrelated issues on `main` in `main_window.py`, `drawing_visual_section.py`, `docs/IdeasGathering/parallax_scenes_and_layers_concept.md`)

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# To be populated during QA
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 13 user turns / 73 agent steps
- **Phases (Tools & Turns):** Prep: 30 tools (11 user turns) | Impl: 73 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 0 calls (before first code edit) | Prep Orient: 30 calls
- **Total Tool Invocations:** 103
- **Top Tools:** `run_command`: 47 (45.6%), `edit_file`: 31 (30.1%), `read_file`: 22 (21.4%), `write_file`: 3 (2.9%)
- **Code Churn:** +306 / -190 lines (Net: +116, Total: 496 across 13 files)
- **Read-to-Write Ratio:** 1.60 | **AST-to-View Ratio:** 0.05 | **Targeted Inspection Ratio:** 0.09

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `registries.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/registries/registries.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'registries.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (3 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (22 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-251-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
