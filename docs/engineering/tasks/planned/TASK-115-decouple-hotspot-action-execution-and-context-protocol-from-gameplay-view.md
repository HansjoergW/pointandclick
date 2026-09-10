---
id: TASK-115
title: Decouple Hotspot Action Execution and Context Protocol from PACGameplayView
type: task
status: planned
task_type: REFACTORING
description: Decouple HotspotActionContext and hotspot action execution from PACGameplayView so that the view no longer acts as a delegating facade for trigger_dialog_or_knot and change_scene.
tags: [task, refactoring, presentation, core, registries, hotspot, context, coordinators, architecture]
conversation_id: "43e4d9b9-2a20-44d6-af3e-937e2b7da766"
references:
  requirement: null
  bug_report: null
  adr: docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md
  guidelines: docs/engineering/guidelines/architecture/layers_module_guideline.md
---

# TASK-115: Decouple Hotspot Action Execution and Context Protocol from PACGameplayView

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-008-game-context-and-environment-builder.md](../../../product/architecture/adr/ADR-008-game-context-and-environment-builder.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `43e4d9b9-2a20-44d6-af3e-937e2b7da766`
  - **Design & Thought Log:** [TASK-115-thoughts.md](../../../scratch/TASK-115-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-115-logs.zip](./TASK-115-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` currently still hosts forwarding methods such as `trigger_dialog_or_knot` and `change_scene` solely to satisfy the `HotspotActionContext` protocol (`src/pacframework/core/registries/hotspot_action.py`). When `InteractionCoordinator.execute_hotspot_action` dispatches a hotspot action, it passes `context=view`. This forces `PACGameplayView` to remain coupled as a facade to low-level action dispatching, preventing it from being a purely reactive presentation view. The goal is to decouple hotspot action execution from `PACGameplayView` by providing a dedicated action context or routing action triggers via EventBus / coordinators.

### 2. Problems & Architectural Debt Identified
1. **Unwanted Facade Coupling in Presentation View:**
   `PACGameplayView` should be responsible for rendering and input routing, not acting as an execution context for narrative dialogue knots or scene transitions.
2. **Ambiguous Context Abstraction:**
   `HotspotActionContext` resides in `pacframework.core.registries.hotspot_action`, yet it exposes methods like `trigger_dialog_or_knot` and properties like `dialog_ui` which directly mix core logic with presentation UI elements.
3. **Redundant Forwarding Chains:**
   `InteractionCoordinator` forwards to `HotspotActionRegistry.dispatch(context=view)` -> which calls `context.trigger_dialog_or_knot` -> which forwards to `view.narrative_coordinator.trigger_dialog_or_knot`.

### 3. Solution Options to Evaluate in Review
- **Option 1 (Dedicated Execution Context / Facade):**
  Introduce an explicit `HotspotExecutionContext` (or reuse `CommandContext` / `GameContext`) passed to the registry instead of `view`.
- **Option 2 (Event-Driven Hotspot Actions):**
  Refactor hotspot action handlers (`ink:`, `msg:`, `scene:`, etc.) to publish request events (`TriggerDialogRequestedEvent`, `SceneChangeRequestedEvent`) directly via `EventBus` without needing method callbacks on `context`.
- **Option 3 (Coordinator Direct Context):**
  Let `InteractionCoordinator` pass a focused context containing `narrative_coordinator`, `scene_coordinator`, etc.

### 4. Functional & Technical Acceptance Criteria
- [ ] `HotspotActionContext` protocol no longer requires `PACGameplayView` as its implementing target.
- [ ] `PACGameplayView.trigger_dialog_or_knot` can be removed or decoupled from hotspot dispatching.
- [ ] Hotspot action handlers dispatch actions either via `EventBus` or via a dedicated context object.
- [ ] All existing hotspot, narrative, and scene transition tests pass without regressions.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 5. Architecture & Design Specification (To be refined during Review)
- **Data Model Changes:** None.
- **Interface & API Changes:** Review and adjust `HotspotActionContext` protocol in `pacframework.core.registries.hotspot_action`.
- **Design Decisions & Patterns:** EventBus pub/sub or CommandContext pattern.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Core / Registries**
  - [MODIFY] `src/pacframework/core/registries/hotspot_action.py`
- [ ] **Component: Presentation / Coordinators**
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
- [ ] **Component: Presentation / Views**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.
- [ ] No circular dependencies or layering violations.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-115-logs.zip`.
- [ ] Update metadata and archive task.
