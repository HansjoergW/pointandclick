---
id: TASK-111
title: Decouple GameplayView Subsystem and UI Initialization into GameplayViewInitializer
type: task
status: planned
task_type: REFACTORING
description: Extract subsystem resolution, fallback instantiation, and UI component bootstrapping from PACGameplayView.__init__ into a dedicated GameplayViewInitializer helper.
tags: [task, refactoring, presentation, gameplay-view, initialization, architecture]
conversation_id: "2e7fe33b-3dc8-4464-9092-e2cb85f97653"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-111: Decouple GameplayView Subsystem and UI Initialization into GameplayViewInitializer

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `2e7fe33b-3dc8-4464-9092-e2cb85f97653`
  - **Design & Thought Log:** [TASK-111-thoughts.md](../../../scratch/TASK-111-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-111-logs.zip](./TASK-111-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView.__init__` contains extensive setup logic (~250-300 lines) resolving default subsystem managers (`LocalizationManager`, `SceneManager`, `InventoryManager`, `PlayerCharacterEntity`, `SaveGameManager`, `AudioManager`), assembling default UI elements (`DefaultDialogUI`, `DefaultInventoryUI`, `DefaultMenuUI`, `SaveLoadModalUI`, `PauseModalUI`), and setting up cameras and sections. The goal is to extract this bootstrapping and defaulting logic into a dedicated helper/factory class `GameplayViewInitializer` under `pacframework.presentation.initialization`, reducing `PACGameplayView` line count drastically and separating configuration bootstrapping from view lifecycle management.

### 2. Functional & Technical Acceptance Criteria
- [ ] `GameplayViewInitializer` exists under `src/pacframework/presentation/initialization/view_initializer.py` (or similar presentation namespace).
- [ ] All private subsystem initializer methods (`_init_localization`, `_init_scene_manager`, `_init_inventory`, `_init_player`, `_init_ui_subsystems`, `_init_viewports_and_cameras`) are removed from `PACGameplayView` or delegated to `GameplayViewInitializer`.
- [ ] Existing `PACGameplayView` public interface and dependency injection capabilities in `__init__` remain intact and functional.
- [ ] All existing unit, integration, and compliance tests pass without regressions.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Introduce `GameplayViewInitializer` (or `GameplayViewBootstrapper`) with structured initialization methods. `PACGameplayView.__init__` invokes the initializer or receives bundled subsystems.
- **Design Decisions & Patterns:** Separation of Concerns (Creation/Wiring vs. Execution/Rendering).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation / Initialization**
  - [NEW] `src/pacframework/presentation/initialization/view_initializer.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/presentation/initialization/test_view_initializer.py`
  - [MODIFY] `tests/functional/presentation/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.
- [ ] No circular imports between `initialization` and `views`.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-111-logs.zip`.
- [ ] Update metadata and archive task.
