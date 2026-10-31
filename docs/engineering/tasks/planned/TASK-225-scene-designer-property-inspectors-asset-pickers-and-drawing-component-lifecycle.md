---
id: TASK-225
title: "Scene Designer Property Inspectors, Asset Pickers, and Drawing Component Lifecycle"
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: "Implement specialized environment, player, and entrances inspectors, scoped visual/audio asset pickers with previews, a unified extensible drawing component inspector with focus anchors, dynamic component lifecycle, and comprehensive E2E tests."
tags: [designer, inspector, asset_picker, audio_preview, drawings, components, entrances, perspective_scaling, e2e]
---

# TASK-225: Scene Designer Property Inspectors, Asset Pickers, and Drawing Component Lifecycle

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
  - Architecture: [scene_designer_inspector.md](../../../product/architecture/subsystems/scene_designer_inspector.md)
  - SpecSession: [SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md](../../specs/active/SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md)
  - E2E Use Case: [UC-DSN-003-property-inspector-editing-and-component-lifecycle.md](../../../product/usecases/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `e062eb5b-0b1f-4cc7-8874-115e95c9b93b`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-225-preparation-logs.zip](./TASK-225-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-225-logs.zip](./TASK-225-logs.zip)
    - Retrospective Logs: [TASK-225-retro-logs.zip](./TASK-225-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a fully comprehensive, extensible Property Inspector system for the Scene Designer that covers all scene configuration aspects: scoped asset pickers with thumbnail previews and audio auditioning, dedicated environment and player/entrances inspectors, a unified composite drawing inspector with focus anchors, dynamic component attachment/detachment, and an automated E2E test suite validating the workflow end-to-end.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Scoped Asset Pickers):** Scoped image asset dialog restricted to `assets/backgrounds/`, `assets/objects/`, `assets/sprites/` displaying thumbnail previews and dimensions; audio picker restricted to `assets/audio/` with an interactive play/stop preview button (`F-DSN-INSPECTOR-007`).
- [ ] **AC-2 (Environment & Audio Inspectors):** Selecting Background or Foreground displays image dimensions and asset selector; selecting Audio displays independent `music` and `ambience` sections with volume sliders, loop checkboxes, and fade spinboxes (`F-DSN-INSPECTOR-008`).
- [ ] **AC-3 (Player & Entrances Inspectors):** Selecting Player displays numeric start point spinners ($X, Y$) and perspective scaling controls; selecting Entrances displays a table widget to add, edit, or delete scene entrances (`F-DSN-INSPECTOR-009`).
- [ ] **AC-4 (Unified Drawing Inspector & Focus Anchor):** Selecting a drawing parent node or any of its component subnodes (`Visual`, `Movement`, `Hotspot`, `Obstacle`) displays the complete entity card stack; clicking a subnode auto-scrolls to and accents the corresponding section without reloading the inspector form (`F-DSN-INSPECTOR-004`).
- [ ] **AC-5 (Static Image Drawbox Controls):** Static image drawings expose responsive double spinners for `drawbox` ($X_1, Y_1, X_2, Y_2$) with auto-aspect calculation and canvas gizmo synchronization (`F-DSN-INSPECTOR-004-C-006`).
- [ ] **AC-6 (Dynamic Component Lifecycle):** Drawing inspector provides explicit `[+ Add Component]` and removal actions to attach or detach movement strategies, hotspots, or obstacles with atomic undo (`F-DSN-INSPECTOR-004-C-007`).
- [ ] **AC-7 (Extensible Registry & Metadata Fallback):** Pluggable `EntityInspectorSectionRegistry` allowing custom/external component registration and metadata-driven fallback inspection (`F-DSN-INSPECTOR-010`).
- [ ] **AC-8 (Scene Entity Creation & Deletion):** Scene tree context menus and toolbar allow adding new drawings with a creation dialog and deleting drawings via atomic undo (`F-DSN-HIERARCHY-005`).
- [ ] **AC-9 (E2E Automated Verification):** Comprehensive PySide6 E2E test verifying the full workflow (`UC-DSN-003`) following the Page Object facade pattern and Action-State DSL.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Pre-Flight Module Size & Decomposition Check (CDE-PYT-018 / CDE-TST-011)
To ensure no file exceeds 400 LOC, inspector sections, pickers, and dialogs are decomposed into focused submodules:

| Planned File Path | Current LOC | Estimated Addition | Action / Strategy |
| :--- | :--- | :--- | :--- |
| `src/pacdesigner/inspector/drawing_inspector.py` | 219 | -120 | Decompose into composite container delegating to registry |
| `src/pacdesigner/inspector/composite_drawing_inspector.py` | NEW | ~160 | Dedicated accordion card container with focus anchor |
| `src/pacdesigner/inspector/environment/environment_inspector.py` | NEW | ~120 | Background and foreground image inspector |
| `src/pacdesigner/inspector/environment/audio_inspector.py` | NEW | ~140 | Multi-channel audio inspector with volume sliders |
| `src/pacdesigner/inspector/player/player_inspector.py` | NEW | ~130 | Player start and perspective scaling section |
| `src/pacdesigner/inspector/player/entrances_inspector.py` | NEW | ~140 | Scene entrances table widget and actions |
| `src/pacdesigner/inspector/dialogs/scoped_asset_picker.py` | NEW | ~160 | Scoped visual image asset picker with thumbnails |
| `src/pacdesigner/inspector/dialogs/audio_preview_picker.py` | NEW | ~140 | Scoped audio picker with QMediaPlayer preview |
| `src/pacdesigner/inspector/registry/entity_section_registry.py` | NEW | ~90 | Pluggable component section registry |
| `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` | NEW | ~220 | E2E test executing UC-DSN-003 |

#### Work Packages (Sequential Execution)
- **WP1: Scoped Asset Pickers & Audio Preview**
  - Source: `src/pacdesigner/inspector/dialogs/`
  - Tests: `tests/functional/unit/pacdesigner/inspector/dialogs/`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP2: Environment & Player / Entrances Inspectors**
  - Source: `src/pacdesigner/inspector/environment/`, `src/pacdesigner/inspector/player/`
  - Tests: `tests/functional/unit/pacdesigner/inspector/environment/`, `tests/functional/unit/pacdesigner/inspector/player/`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP3: Extensible Component Section Registry & Unified Drawing Inspector**
  - Source: `src/pacdesigner/inspector/registry/`, `src/pacdesigner/inspector/drawing/`
  - Tests: `tests/functional/unit/pacdesigner/inspector/drawing/`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP4: Drawing Lifecycle (Creation & Deletion in Tree/Toolbar)**
  - Source: `src/pacdesigner/hierarchy/`, `src/pacdesigner/commands/`
  - Tests: `tests/functional/unit/pacdesigner/hierarchy/`
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
- **WP5: E2E Automated Verification & Full QA Quality Gate**
  - Source: `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py`, `DesignerAppDriver`
  - Gate: Full `poetry run python run_qa.py` suite (>90% coverage, Pyright, Ruff).

---

## II. HOW (Execution & Tracking)
<!-- To be populated during implementation -->

---

## III. QA (Verification & Quality Gate)
<!-- To be populated during implementation -->

---

## IV. Retrospective & Efficiency Analysis
<!-- To be populated during task retro -->

---

## V. Post-Implementation & Archiving
<!-- To be executed during finalize-task -->

