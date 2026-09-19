---
id: TASK-119
title: Enforce Reactive Encapsulation and Eliminate Direct Mutation Calls on Event Consuming Components
type: task
status: validating
task_type: REFACTORING
description: Establish rule ARC-LAY-011 and automated compliance tests to enforce reactive encapsulation, eliminate direct mutation calls on event-consuming coordinators/views, and remove legacy non-event-bus fallbacks.
tags: [task, refactoring, architecture, event-bus, reactive-encapsulation, compliance, layers]
conversation_id: "7e837bc7-4f79-4d5d-b268-f67f92afd3de"
references:
  requirement: null
  bug_report: null
  adr: docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md
  guidelines: docs/engineering/guidelines/architecture/layers_module_guideline.md
---

# TASK-119: Enforce Reactive Encapsulation and Eliminate Direct Mutation Calls on Event Consuming Components

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
  - Preceding Tasks:
    - [docs/engineering/tasks/archive/TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md](../../../engineering/tasks/archive/TASK-115-decouple-hotspot-action-execution-and-context-protocol-from-gameplay-view.md)
    - [docs/product/architecture/subsystems/event_bus.md](../../../product/architecture/subsystems/event_bus.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `7e837bc7-4f79-4d5d-b268-f67f92afd3de`
  - **Design & Thought Log:** [TASK-119-thoughts.md](../../../scratch/TASK-119-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-119-logs.zip](./TASK-119-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Direct Mutation Invocations on Event Consumers:** Classes consuming request events (e.g. `SceneTransitionCoordinator`, `SaveLoadCoordinator`, `NarrativeCoordinator`) must not be called directly for state mutations or command execution from outer classes, sibling coordinators, or UI handlers.
- 📡 **Exclusive Event Publication:** All cross-component mutations (scene switches, save/load triggers, dialogue starts, camera movements) must strictly go through `event_bus.publish(event=...)`.
- 🚫 **No Legacy Non-EventBus Fallback Branches:** Eliminate conditional fallback code like `if self.event_bus is not None: ... else: view.scene_coordinator.change_scene(...)`. The `event_bus` is guaranteed to be present.
- 🔒 **Zero Positional Arguments Policy:** Public methods, functions, and dataclasses must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Following the establishment of the EventBus in TASK-110 and the migration of action registries in TASK-115, the core architecture requires that event-consuming classes adhere to **Reactive Encapsulation**.
Currently, residual direct imperative calls and non-event fallbacks still exist in presentation code (e.g., `SaveLoadCoordinator` calling `view.scene_coordinator.change_scene(...)` when event_bus check fails, or `SceneCommand` checking `if context.scene_coordinator is not None:`).
Furthermore, while rule `ARC-LAY-009` forbids presentation calls in *Core registries*, there is no automated compliance test preventing other classes or presentation coordinators from directly calling mutation methods on sibling coordinators or view facades.

The goal of this task is to:
1. Formulate and document architectural guideline rule **`ARC-LAY-011: Reactive Encapsulation of Event-Consuming Components`** in `docs/engineering/guidelines/architecture/layers_module_guideline.md`.
2. Implement automated AST-based compliance tests in `tests/compliance/architecture/test_reactive_encapsulation.py` ensuring that:
   - Mutation methods on event-consuming coordinators (e.g. `change_scene()`, `save_game()`, `load_game()`, `trigger_dialog_or_knot()`) are not invoked directly by other classes across `src/pacframework/` (outside tests and coordinator self-dispatch).
   - No defensive `if self.event_bus is None: call_direct()` fallback blocks exist in coordinators.
3. Clean up the existing direct calls and fallback branches in `src/pacframework/presentation/`:
   - Refactor `SaveLoadCoordinator.load_game()` to unconditionally publish `SceneChangeRequestedEvent`.
   - Refactor `SceneCommand` to publish `SceneChangeRequestedEvent` via `context.event_bus`.
   - Ensure `CommandContext` provides a non-optional `event_bus`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Rule ARC-LAY-011 Documented:** Guideline document `layers_module_guideline.md` contains rule `ARC-LAY-011` with rationale, good/bad examples, and compliance checklist item.
- [ ] **Compliance Test ARC-LAY-011-C-01:** AST test verifies that no production files in `src/pacframework/` perform direct calls to coordinator mutation methods (`scene_coordinator.change_scene`, `save_load_coordinator.save_game`, etc.).
- [ ] **Compliance Test ARC-LAY-011-C-02:** AST test verifies that coordinators do not contain legacy fallback branches bypassing the `event_bus`.
- [ ] **Clean Presentation Codebase:** All existing direct cross-coordinator mutation calls in `save_load_coordinator.py` and `scene_commands.py` are refactored to pure `event_bus.publish(...)`.
- [ ] **100% QA Pass:** Full test suite, linting, typechecking (`poetry run python run_qa.py`) pass with 0 errors and coverage >= 90%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Legitimate Invocations of Event-Consuming Components:**
  1. *Instantiation / Dependency Injection:* Factory / Builder instantiating `Coordinator(view=..., event_bus=...)`.
  2. *Gameloop Lifecycle Hooks:* Calling deterministic loop ticks `update(delta_time)` or `draw()` directly from the view.
  3. *Internal Event Handlers:* The coordinator's own `_handle_*_request` method delegating internally to its private/protected execution logic.
- **Forbidden Invocations:**
  - Any external class calling `coordinator.change_scene(...)`, `coordinator.save_game(...)`, `coordinator.load_game(...)`, `coordinator.trigger_dialog_or_knot(...)`.
- **Reference Document:** [docs/product/architecture/subsystems/event_bus.md](../../../product/architecture/subsystems/event_bus.md).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Guidelines & Documentation
- [x] **Modify:** `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Add ARC-LAY-011)

#### Compliance Tests
- [x] **New:** `tests/compliance/architecture/test_reactive_encapsulation.py`

#### Source Code Changes
- [x] **Modify:** `src/pacframework/presentation/coordinators/save_load_coordinator.py`
- [x] **Modify:** `src/pacframework/presentation/coordinators/interaction_coordinator.py`
- [x] **Modify:** `src/pacframework/presentation/commands/scene_commands.py`
- [x] **Modify:** `src/pacframework/presentation/commands/save_load_commands.py`
- [x] **Modify:** `src/pacframework/presentation/commands/gameplay_control_commands.py`
- [x] **Modify:** `src/pacframework/presentation/commands/base.py`
- [x] **Modify:** `src/pacframework/core/registries/input.py`

#### Test Code Changes
- [x] **Modify:** `tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`
- [x] **Modify:** `tests/functional/unit/pacframework/presentation/commands/test_scene_commands.py`
- [x] **Modify:** `tests/functional/unit/pacframework/presentation/commands/test_save_load_commands.py`
- [x] **Modify:** `tests/functional/unit/pacframework/presentation/commands/test_gameplay_control_commands.py`
- [x] **Modify:** `tests/functional/unit/pacframework/presentation/commands/test_base.py`
- [x] **Modify:** `tests/functional/unit/pacframework/core/registries/test_input.py`

### 3. Execution Log / Notes
- Defined `ARC-LAY-011: Reactive Encapsulation of Event-Consuming Components` in `layers_module_guideline.md`.
- Implemented AST-based compliance tests in `tests/compliance/architecture/test_reactive_encapsulation.py` asserting no external calls to coordinator mutation methods and no bypass fallbacks.
- Eliminated all legacy direct-mutation bypasses across commands and coordinators (`scene_commands.py`, `save_load_commands.py`, `gameplay_control_commands.py`, `save_load_coordinator.py`, `interaction_coordinator.py`, `input.py`).
- Required non-optional `event_bus: EventBus` in `CommandContext` and updated all unit tests accordingly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/architecture/test_reactive_encapsulation.py -v` -> 2 passed
- [x] **Full QA Suite:** `poetry run python run_qa.py` -> All checks passed (Ruff, Pyright, Functional, Compliance for both framework and demo_game).

### 2. Compliance Check
- [x] Layer boundaries and reactive encapsulation are enforced automatically.
- [x] Test coverage meets framework threshold (>= 90%).

### 3. Test & Verification Output
```bash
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
- [ ] Zip the conversation log folder to `TASK-119-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
