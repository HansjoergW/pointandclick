---
id: TASK-110
title: Implement EventBus Registry and Radically Decouple PACGameplayView
type: task
status: in_progress
task_type: REFACTORING
description: Introduce strongly-typed EventBus (Pub/Sub) with Request and Notification events, eliminate middle-man forwarding methods in PACGameplayView, and enable developer extensibility.
tags: [task, refactoring, event-bus, event-registry, presentation, gameplay-view, extensibility, architecture]
conversation_id: "e33d13e6-84ed-4072-851f-5037e727b1e1"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-007-EVENT-BUS-AND-RADICAL-VIEW-DECOUPLING
---

# TASK-110: Implement EventBus Registry and Radically Decouple PACGameplayView

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)
  - Feature Specification: [docs/product/feature/events_and_extensibility.md](../../../product/feature/events_and_extensibility.md)
  - Architecture Specifications:
    - [docs/product/architecture/module_dependencies.md](../../../product/architecture/module_dependencies.md)
    - [docs/product/architecture/subsystems/gui.md](../../../product/architecture/subsystems/gui.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `5a1c3424-8093-44f7-b88c-065ba85e225d`
  - **Design & Thought Log:** [TASK-110-thoughts.md](../../../scratch/TASK-110-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-110-logs.zip](./TASK-110-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code. Remove pass-through methods from `PACGameplayView` completely.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` in `pacframework.presentation.views.gameplay_view` still contains over 770 lines of code, functioning primarily as a "Middle Man" / forwarding facade for `save_game`, `load_game`, `capture_thumbnail_bytes`, `open_save_dialog`, `open_load_dialog`, `open_pause_dialog`, `toggle_pause`, and `change_scene`. This bloats the view and prevents game developers and external modules from extending or intercepting game actions.

The goal is to implement a strongly-typed, synchronous Pub/Sub **`EventBus`** in `pacframework.presentation.events`, wire the Presentation Coordinators and UI elements directly to the `EventBus`, and delete all pass-through forwarding methods from `PACGameplayView`. This radically slashes the line count of `PACGameplayView` to < 250 lines (strictly Arcade View lifecycle and input router) while providing game developers with an extensible event API.

### 2. Functional & Technical Acceptance Criteria
- [ ] **EventBus Infrastructure (`pacframework.presentation.events`):**
  - `EventBus` supporting `subscribe(event_type, handler, *, priority=0) -> Callable[[], None]`, `unsubscribe(event_type, handler) -> bool`, and `publish(event: object) -> None`.
  - Type-safe dispatching with support for inheritance/exact type registration.
- [ ] **Standard Typed Event Catalog:**
  - Request Events: `SceneChangeRequestedEvent`, `SaveGameRequestedEvent`, `LoadGameRequestedEvent`, `OpenDialogRequestedEvent`, `TogglePauseRequestedEvent`, `QuitGameRequestedEvent`.
  - Notification Events: `SceneChangedEvent`, `GameSavedEvent`, `GameLoadedEvent`, `PauseStateChangedEvent`, `HotspotInteractedEvent`.
  - All events are immutable dataclasses (`frozen=True, kw_only=True`).
- [ ] **Coordinator & UI Integration:**
  - Coordinators subscribe to their respective request events on the `EventBus`.
  - UI dialogs, buttons, and hotkeys publish request events instead of calling view methods.
  - Subsystems emit notification events upon state completion.
- [ ] **Radical `PACGameplayView` Decoupling:**
  - Delete forwarding methods: `save_game`, `load_game`, `capture_thumbnail_bytes`, `open_save_dialog`, `open_load_dialog`, `open_pause_dialog`, `toggle_pause`, `change_scene`.
  - View delegates `on_key_press` and UI interactions to the `EventBus` and `PriorityUIManager`.
  - View line count reduced to < 250 lines.
- [ ] **Custom Event Extensibility:**
  - Verified by tests: custom user-defined event dataclasses can be registered and dispatched without framework modification.
- [ ] **Quality Gate:**
  - Full test suite passes: `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - New event dataclasses in `pacframework.presentation.events.events`.
- **Interface & API Changes:**
  - New class `EventBus` in `pacframework.presentation.events.bus`.
  - Removal of pass-through methods from `PACGameplayView`.
- **Design Decisions & Patterns:**
  - Pub/Sub Event Registry Pattern with strongly typed dataclasses and priority-ordered execution.
- **ADR Reference:**
  - [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: presentation.events**
  - [NEW] `src/pacframework/presentation/events/__init__.py`
  - [NEW] `src/pacframework/presentation/events/bus.py`
  - [NEW] `src/pacframework/presentation/events/events.py`
- [x] **Component: presentation.coordinators**
  - [MODIFY] `src/pacframework/presentation/coordinators/scene_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/audio_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`
- [x] **Component: presentation.views**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [x] **Component: presentation.commands**
  - [MODIFY] `src/pacframework/presentation/commands/base.py`
  - [MODIFY] `src/pacframework/presentation/commands/save_load_commands.py`
  - [MODIFY] `src/pacframework/presentation/commands/scene_commands.py`
  - [MODIFY] `src/pacframework/presentation/commands/gameplay_control_commands.py`
- [x] **Component: core.registries**
  - [MODIFY] `src/pacframework/core/registries/input.py`
  - [MODIFY] `src/pacframework/core/registries/hotspot_action.py`
  - [MODIFY] `src/pacframework/core/engine/controls_config.py`

#### Test Code Changes
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/presentation/events/test_bus.py`
  - [NEW] `tests/functional/unit/pacframework/presentation/events/test_events.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_save_load_commands.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_scene_commands.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_gameplay_control_commands.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/views/test_gameplay_view_audio.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_input.py`
  - [MODIFY] `demo_game/tests/test_main.py`
- [x] **Integration & Smoke Tests**
  - [MODIFY] `tests/functional/integration/game/views/test_gameplay_loop.py`

### 3. Execution Log / Notes
- Created strongly-typed `EventBus` pub/sub registry in `pacframework.presentation.events` with polymorphic dispatch and priority ordering.
- Implemented complete Request and Notification event catalog (`frozen=True, kw_only=True`).
- Deleted pass-through middleman forwarding methods from `PACGameplayView` (`save_game`, `load_game`, `capture_thumbnail_bytes`, `open_save_dialog`, `open_load_dialog`, `open_pause_dialog`, `toggle_pause`, `change_scene`).
- Wired coordinators directly to `EventBus` request events, emitting domain notification events upon state change.
- Decoupled UI controls and hotkeys to dispatch via `EventBus` request events.
- Enforced strict Clean Architecture layer separation (core modules do not import presentation events).
- Added isolated copy semantics to `InputActionRegistry` to avoid mutating global singleton in view instances.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/events/`
- [x] **Integration Tests:** `poetry run pytest tests/functional/integration/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (>= 90%).

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-110-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
