---
id: TASK-248
title: Integrate LPC Sprite Creator into PacDesigner UI and Settings
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-248: Integrate LpcSpriteCreatorDialog into PacDesigner Tools menu, toolbar, Inspector Create Sprite button for animated drawables, and persistent settings."
tags: [task, feature_implementation, pacdesigner, lpc, sprite-creator, inspector]
---

# TASK-248: Integrate LPC Sprite Creator into PacDesigner UI and Settings

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [DSN-LPC-SPRITE-CREATOR.md](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-LPC-SPRITE-CREATOR.md) (`F-DSN-LPC-SPRITE-CREATOR-001`)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `9d77a5cc-4770-4b3a-803a-79ce6bd9d505`
  - **Implementation Conversation ID:** `9d77a5cc-4770-4b3a-803a-79ce6bd9d505`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** `None`
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-248-preparation-logs.zip](./TASK-248-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-248-logs.zip](./TASK-248-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-248-retro-logs.zip](./TASK-248-retro-logs.zip) (Optional)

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
Integrate the `LpcSpriteCreatorDialog` into PacDesigner's main window (`Tools -> LPC Sprite Creator...` and optional toolbar action), add a `Create Sprite` button next to the Open/Browse button in the Inspector for animated drawables, and persist the configurable LPC spritesheet resources directory in PacDesigner's saved configuration.

### 2. Functional & Technical Acceptance Criteria
- [ ] `Tools -> LPC Sprite Creator...` (and toolbar button) opens `LpcSpriteCreatorDialog` defaulting to `<project>/assets/sprites/` as the output directory.
- [ ] The Inspector for animated drawables (`DrawingVisualSection`) displays a `Create Sprite` button next to Open/Browse; exporting from it automatically assigns the exported `<id>.yaml` to the active entity.
- [ ] The LPC spritesheet resources directory is configurable and persisted in PacDesigner's saved configuration (defaulting to `localtools/lpc-spritesheets/` if unset).
- [ ] An automated PySide6 E2E test under `tests/functional/e2e/pacdesigner/` verifies opening the LPC Sprite Creator from PacDesigner, selecting layers, and exporting/assigning a sprite.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Extend PacDesigner's persisted workspace configuration in `WorkspaceCoordinator` (`src/pacdesigner/app/workspace_coordinator.py`) with `lpc_spritesheets_dir: str` (defaulting to `"localtools/lpc-spritesheets/"`).
- **Interface & API Changes:**
  - `WorkspaceCoordinator`: Add getter/setter or property for `lpc_spritesheets_dir` persisted alongside existing workspace settings.
  - `LpcSpriteCreatorDialog` (`src/pacdesigner/sprite_creator/dialog.py`): Add `sprite_exported = Signal(Path)` emitted when `<id>.yaml` is exported.
  - `MainWindow` (`src/pacdesigner/app/main_window.py`): Add `Tools -> LPC Sprite Creator...` menu item, toolbar button in the Tools zone, `Tools -> Set LPC Spritesheets Directory...` action, and `_open_lpc_sprite_creator(*, on_exported: Callable[[Path], None] | None = None) -> None` handler.
  - `DrawingVisualSection` (`src/pacdesigner/inspector/drawing_visual_section.py`): Add `Create Sprite` `QPushButton` next to Open/Browse for animated drawables, wired to open `LpcSpriteCreatorDialog` and connect `sprite_exported` to assign the exported `<id>.yaml` path to the active drawable's sprite field.
  - `DesignerAppDriver` (`tests/functional/e2e/pacdesigner/support/designer_driver.py`): Add E2E driver helper methods for opening LPC Sprite Creator and triggering export/assignment.
- **Design Decisions & Patterns:**
  - Reuse `LpcSpriteCreatorDialog` from `pacdesigner.sprite_creator.dialog` without duplicating sprite-composition logic.
  - Pass `lpc_spritesheets_dir` from `WorkspaceCoordinator` and default output directory (`<project>/assets/sprites/`) into `LpcSpriteCreatorDialog` at construction.
  - Follow `CDE-QT6` and `LL-IMP-003` for headless PySide6 dialog testing (no blocking native modal dialogs in tests).
- **Declarative Overrides & Behavior Suppression:** None.
- **Target Files & Work Packages:**
  - **WP1: Persistent LPC Settings & MainWindow Entry Points**
    - Source: `src/pacdesigner/app/workspace_coordinator.py`, `src/pacdesigner/app/main_window.py`, `src/pacdesigner/assets/icons/sprite-creator.svg`
    - Tests: `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py`, `tests/functional/unit/pacdesigner/app/test_main_window.py`
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py tests/functional/unit/pacdesigner/app/test_main_window.py` + `poetry run python run_qa.py --preflight`
  - **WP2: Inspector `Create Sprite` Button & Auto-Assignment**
    - Source: `src/pacdesigner/sprite_creator/dialog.py` (`sprite_exported` signal), `src/pacdesigner/inspector/drawing_visual_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - Gate: `poetry run pytest tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` + `poetry run python run_qa.py --preflight`
  - **WP3: PySide6 E2E Test & Full Quality Gate**
    - Source: `tests/functional/e2e/pacdesigner/support/designer_driver.py`
    - Tests: `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py`
    - Verification: `poetry run pytest tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` + `poetry run python run_qa.py`
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/app/workspace_coordinator.py` | Source | 259 | ~25 | Keep |
  | `src/pacdesigner/app/main_window.py` | Source | 487 | ~30 | Advisory (~517 LOC; keep cohesive or extract action helper) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 283 | ~30 | Keep |
  | `tests/functional/unit/pacdesigner/app/test_workspace_coordinator.py` | Test | 149 | ~30 | Keep |
  | `tests/functional/unit/pacdesigner/app/test_main_window.py` | Test | 258 | ~35 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 108 | ~40 | Keep |
  | `tests/functional/e2e/pacdesigner/test_lpc_sprite_creator_e2e.py` | Test | 0 (new) | ~100 | Keep |
- **ADR Reference:** None.

---

## II. HOW (Implementation Log)
*To be filled out continuously during implementation.*

---

## III. QA (Quality Gate & Verification)
- [x] `poetry run python run_qa.py` (Targeted unit & E2E tests for WP1–WP3 passed: 13/13)
