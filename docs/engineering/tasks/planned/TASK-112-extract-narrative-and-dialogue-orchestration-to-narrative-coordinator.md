---
id: TASK-112
title: Extract Narrative and Dialogue Orchestration to NarrativeCoordinator
type: task
status: ready_to_implement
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
- **Status:** READY_TO_IMPLEMENT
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
`PACGameplayView` currently houses dialogue orchestration methods such as `evaluate_condition_variable`, `_handle_ink_event`, `_evaluate_ink_dialog`, and `trigger_dialog_or_knot` (~60-80 lines). In line with the existing coordinator pattern (`SceneTransitionCoordinator`, `GameplayAudioCoordinator`, `SaveLoadCoordinator`, `InteractionCoordinator`), this narrative and dialogue handling should be encapsulated in a dedicated `NarrativeCoordinator`. It leverages the subsystems accessible via `view`, further streamlining `PACGameplayView` and unifying coordinator responsibilities.

### 2. Functional & Technical Acceptance Criteria
- [ ] `NarrativeCoordinator` is implemented in `src/pacframework/presentation/coordinators/narrative_coordinator.py`.
- [ ] Ink knot evaluation, event splitting (immediate vs. deferred `CHANGE_SCENE`), localized string resolution, and dialogue UI display are moved from `PACGameplayView` to `NarrativeCoordinator`.
- [ ] `NarrativeCoordinator` subscribes to `TriggerDialogRequestedEvent` via `EventBus` and is exposed through `CommandContext` as `narrative_coordinator`.
- [ ] `PACGameplayView` delegates narrative calls (`trigger_dialog_or_knot`, `evaluate_condition_variable`) to `self.narrative_coordinator`.
- [ ] `CutsceneRunner.dialog_trigger_fn` connects directly to `self.narrative_coordinator.trigger_dialog_or_knot`.
- [ ] All existing dialog, ink, cutscene, and story tests pass without regressions.
- [ ] Layer architecture (ARC-LAY) is maintained: `NarrativeCoordinator` resides strictly in the `presentation` layer and respects downward dependency flow.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model & Events Changes:**
  - Introduce `TriggerDialogRequestedEvent` in `src/pacframework/presentation/events/events.py`:
    ```python
    @dataclass(frozen=True, kw_only=True)
    class TriggerDialogRequestedEvent:
        """Request triggering a dialog message or Ink knot evaluation."""
        dialog_payload: str
        speaker_name: str | None = None
    ```
  - Export `TriggerDialogRequestedEvent` in `src/pacframework/presentation/events/__init__.py`.
- **Interface & API Changes:**
  - Introduce `NarrativeCoordinator` in `src/pacframework/presentation/coordinators/narrative_coordinator.py`:
    ```python
    class NarrativeCoordinator:
        def __init__(self, *, view: PACGameplayView, event_bus: EventBus | None = None) -> None: ...
        def trigger_dialog_or_knot(self, *, dialog_payload: str, speaker_name: str | None = None) -> None: ...
        def evaluate_ink_dialog(self, *, knot_name: str, speaker_name: str | None = None) -> None: ...
        def handle_ink_event(self, *, event_name: str, event_arg: str) -> None: ...
        def evaluate_condition_variable(self, *, var_name: str) -> bool: ...
    ```
  - Export `NarrativeCoordinator` in `src/pacframework/presentation/coordinators/__init__.py`.
  - Add `narrative_coordinator: NarrativeCoordinator | None = None` to `CommandContext` in `src/pacframework/presentation/commands/base.py`.
- **Design Decisions & Patterns:**
  - Presentation coordinator pattern consistent with `SceneTransitionCoordinator` and `GameplayAudioCoordinator`.
  - `PACGameplayView` keeps `trigger_dialog_or_knot` and `evaluate_condition_variable` as thin delegator methods to fulfill the `HotspotActionContext` protocol without breaking core contracts.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines (especially ARC-LAY).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation / Events**
  - [MODIFY] `src/pacframework/presentation/events/events.py`
  - [MODIFY] `src/pacframework/presentation/events/__init__.py`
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
