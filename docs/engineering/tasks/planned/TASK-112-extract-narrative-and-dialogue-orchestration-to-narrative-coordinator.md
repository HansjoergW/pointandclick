---
id: TASK-112
title: Extract Narrative and Dialogue Orchestration to NarrativeCoordinator
type: task
status: planned
task_type: REFACTORING
description: Extract Ink dialogue evaluation, deferred scene transitions, speaker translation, and dialogue event dispatching from PACGameplayView into a dedicated NarrativeCoordinator.
tags: [task, refactoring, presentation, coordinators, narrative, dialogue, ink, architecture]
conversation_id: "2e7fe33b-3dc8-4464-9092-e2cb85f97653"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
---

# TASK-112: Extract Narrative and Dialogue Orchestration to NarrativeCoordinator

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md](../../../product/architecture/adr/ADR-008-game-context-and-environment-builder.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `2e7fe33b-3dc8-4464-9092-e2cb85f97653`
  - **Design & Thought Log:** [TASK-112-thoughts.md](../../../scratch/TASK-112-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-112-logs.zip](./TASK-112-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` currently houses dialogue orchestration methods such as `evaluate_condition_variable`, `_handle_ink_event`, `_evaluate_ink_dialog`, and `trigger_dialog_or_knot` (~60-80 lines). In line with the existing coordinator pattern (`SceneTransitionCoordinator`, `GameplayAudioCoordinator`, `SaveLoadCoordinator`, `InteractionCoordinator`), this narrative and dialogue handling should be encapsulated in a dedicated `NarrativeCoordinator` (or `DialogCoordinator`). It leverages the subsystems accessible via `GameContext` / `view`, further streamlining `PACGameplayView` and unifying coordinator responsibilities.

### 2. Functional & Technical Acceptance Criteria
- [ ] `NarrativeCoordinator` is implemented in `src/pacframework/presentation/coordinators/narrative_coordinator.py`.
- [ ] Ink knot evaluation, event splitting (immediate vs. deferred `CHANGE_SCENE`), localized string resolution, and dialogue UI display are moved from `PACGameplayView` to `NarrativeCoordinator`.
- [ ] `NarrativeCoordinator` subscribes to dialogue/narrative requests or is invoked via `CommandContext` / `EventBus`.
- [ ] `PACGameplayView` delegates narrative calls to `narrative_coordinator`.
- [ ] All existing dialog, ink, cutscene, and story tests pass without regressions.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** Introduce `NarrativeCoordinator` accepting `view`, `ink_runner`, `dialog_ui`, `loc`, `event_bus`, etc. Add to `CommandContext` if applicable.
- **Design Decisions & Patterns:** Coordinator pattern consistent with `SceneTransitionCoordinator` and `GameplayAudioCoordinator`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation / Coordinators**
  - [NEW] `src/pacframework/presentation/coordinators/narrative_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/__init__.py`
  - [MODIFY] `src/pacframework/presentation/commands/base.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/presentation/coordinators/test_narrative_coordinator.py`
  - [MODIFY] `tests/functional/presentation/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.
- [ ] Coordinator follows single responsibility principle.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-112-logs.zip`.
- [ ] Update metadata and archive task.
