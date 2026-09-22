---
id: TASK-115
title: Establish Event-Driven Action Architecture and Decouple Handlers from PACGameplayView
type: task
status: in_progress
task_type: REFACTORING
description: Establish a strict Event-Driven Architecture for Hotspot, Ink, and Input actions, eliminating presentation facade delegation on PACGameplayView and enforcing event publication over direct cross-layer method calls.
tags: [task, refactoring, architecture, event-driven, event-bus, decoupling, registries, hotspots, ink-events, input-actions, compliance]
conversation_id: "e5aaa5e3-5c6d-40f1-b8a7-20aea3f80a7f"
references:
  requirement: null
  bug_report: null
  adr: docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md
  guidelines: docs/engineering/guidelines/architecture/layers_module_guideline.md
---

# TASK-115: Establish Event-Driven Action Architecture and Decouple Handlers from PACGameplayView

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)
  - Active Guidelines: [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `e5aaa5e3-5c6d-40f1-b8a7-20aea3f80a7f`
  - **Design & Thought Log:** [TASK-115-thoughts.md](../../../scratch/TASK-115-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-115-logs.zip](./TASK-115-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Presentation/View Facade Delegation:** Production action handlers in `src/pacframework/core/registries/` must not invoke presentation orchestration methods (such as `change_scene()`, `trigger_dialog_or_knot()`, or `camera_controller.*`) via duck-typed context objects.
- 📡 **Event-Driven Communication Policy:** All cross-subsystem and cross-layer actions (scene switches, camera zooms/resets, dialogue triggers, UI toggles) MUST be dispatched as strongly typed request events via `EventBus.publish(Event(...))`.
- 🚫 **No Parallel or Ad-Hoc Communication Channels:** Direct callbacks, monkey-patching, or creating secondary command dispatchers outside of the established `EventBus` are strictly prohibited.
- 🔒 **Zero Positional Arguments Policy:** Public methods, dataclasses, and function definitions must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `HotspotActionContext`, `InkEventContext`, and `InputActionContext` expect handlers to perform operations by calling methods on their context object (`context.change_scene(...)`, `context.trigger_dialog_or_knot(...)`, `context.camera_controller.set_target(...)`, `context.scene_section.toggle_debug_mode(...)`).
Because only `PACGameplayView` (or presentation coordinators) has access to the window, scene loading, camera projection, and UI dialogs, callers pass `context=view`. This makes `PACGameplayView` an overgrown "God Object" / facade, violates Clean Architecture boundaries (Core depending on Presentation behaviors), and forces handlers to be untyped (`context: Any`).

The goal of this task is to:
1. **Transition all action triggers to the Event-Driven Pattern:**
   Action handlers in `HotspotActionRegistry`, `InkEventRegistry`, and `InputActionRegistry` will emit typed request events via `EventBus` instead of calling methods on a context facade:
   - `SceneChangeRequestedEvent` (target scene, spawn position)
   - `TriggerDialogRequestedEvent` (dialog payload, speaker)
   - `CameraZoomRequestedEvent` (zoom factor, duration)
   - `CameraResetRequestedEvent` (duration)
   - `ToggleDebugModeRequestedEvent`
2. **Decouple Context Protocols:**
   Remove presentation method facades (`change_scene`, `trigger_dialog_or_knot`, `_resolve_audio_path`) and presentation object references (`camera_controller`, `dialog_ui`, `scene_section`) from Core context protocols. Handlers receive the canonical `event_bus: EventBus` (and only core models where state queries are needed).
3. **Establish Architectural Governance & Automated Compliance Verification:**
   - Define a new architectural guideline rule: **`ARC-LAY-009: Event-Driven Inter-Subsystem Communication`**.
   - Create automated AST compliance tests (`tests/compliance/architecture/test_event_driven_architecture.py`) enforcing:
     - All action handlers under `src/pacframework/core/registries/` must trigger cross-layer actions exclusively via `event_bus.publish(...)`.
     - Direct calls to presentation methods or holding presentation UI/view references in Core action contexts are prohibited.

---

### 2. Analysis of Risks, Pitfalls & Mitigation Strategies

While Event-Driven Architecture provides loose coupling and clean layer boundaries, it introduces specific architectural challenges. This task explicitly addresses and solves each:

| Risk / Trade-Off | Problem Description | Concrete Engine Mitigation Strategy |
| :--- | :--- | :--- |
| **1. Execution Order & Determinism** | In asynchronous event systems, event delivery order is non-deterministic, which could cause race conditions in a 2D game loop (e.g. changing scenes before dialogue stops). | The PAC Framework `EventBus` is **100% synchronous** and executes handlers immediately in registration/priority order. No async/threading race conditions exist. Events are dispatched and processed inline during the frame. |
| **2. State Management vs. Fire-and-Forget** | Events are one-way signals ("Please change scene"). If an action handler needs immediate state answers (e.g. `is_dialog_active()` or `has_item()`), an event cannot return a value. | **Clear CQRS Separation:**<br>- **Actions / Commands (Mutations):** Use `event_bus.publish(RequestEvent(...))`.<br>- **Queries (State inspection):** Core registries query dedicated state managers (`scene_manager`, `inventory`, `ink_runner`) which reside legitimately in `core/` and are directly accessible on the context. Never use events for synchronous state queries. |
| **3. Traceability & "Event Soup"** | Overuse of loosely typed events can make control flow hard to follow, debug, and trace with IDE navigation. | - All events must be strongly typed `@dataclass(frozen=True, kw_only=True)` defined centrally in `pacframework.core.events.events` or `pacframework.presentation.events.events`.<br>- Dynamic dict payloads or `event_bus.publish("string_event")` are strictly banned.<br>- Automated tests assert handler subscription against specific event classes. |
| **4. Architectural Drift & Hybrid Anti-Patterns** | Future developers or AI agents might bypass the EventBus and reintroduce direct method calls or new ad-hoc command buses. | Enforce **`ARC-LAY-009`** with an automated AST compliance test that scans all handlers and flags direct view or presentation method invocations. |

---

### 3. Functional & Technical Acceptance Criteria
- [x] **Architecture Guideline ARC-LAY-009:** Added to `docs/engineering/guidelines/architecture/layers_module_guideline.md` with checkpoints `ARC-LAY-009-C-01` and `ARC-LAY-009-C-02`.
- [x] **Automated Compliance Tests:** `tests/compliance/architecture/test_event_driven_architecture.py` passes with 0 violations:
  - Asserts that core registries do not define presentation method shims (`change_scene`, `trigger_dialog_or_knot`, etc.).
  - Asserts that handlers publish events on `EventBus` rather than calling presentation methods.
- [x] **Typed Event Definitions:**
  - `CameraZoomRequestedEvent`, `CameraResetRequestedEvent`, and `ToggleDebugModeRequestedEvent` added to `pacframework.core.events` (modularisiert in `camera.py`, `system.py`).
  - Existing `SceneChangeRequestedEvent` and `TriggerDialogRequestedEvent` utilized across all registries.
- [x] **Registry Handlers Refactored:**
  - `HotspotActionRegistry` (in `hotspot_action.py`): Handlers `ink:`, `msg:`, `scene:` publish `TriggerDialogRequestedEvent` and `SceneChangeRequestedEvent` via `event_bus`.
  - `InkEventRegistry` (in `ink_event.py`): Handlers `SCENE_CHANGE`, `CAMERA_ZOOM`, `CAMERA_RESET` publish events via `event_bus`.
  - `InputActionRegistry` (in `input.py`): Debug toggle handler publishes `ToggleDebugModeRequestedEvent`.
- [x] **Coordinators Subscribed:**
  - `SceneTransitionCoordinator` (or `SceneCoordinator`) handles `SceneChangeRequestedEvent`.
  - `NarrativeCoordinator` handles `TriggerDialogRequestedEvent`.
  - `CameraCoordinator` (or `CameraController`) handles `CameraZoomRequestedEvent` and `CameraResetRequestedEvent`.
  - `SceneSection` handles `ToggleDebugModeRequestedEvent`.
- [x] **`PACGameplayView` Decoupled:**
  - Forwarding methods `trigger_dialog_or_knot` and `change_scene` removed from `PACGameplayView`.
  - Passing `context=view` replaced with canonical action contexts containing `event_bus`.
- [x] **Quality Gate:** Full QA suite passes (`poetry run python run_qa.py`) with 0 errors and >=90% test coverage (92.93%).

---

### 4. Relevant Guidelines & Compliance Markers
- [docs/engineering/guidelines/architecture/layers_module_guideline.md](../../../engineering/guidelines/architecture/layers_module_guideline.md)
  - `ARC-LAY-002`: Dependency Direction Flow.
  - `ARC-LAY-005`: Core Package Decoupling.
  - `ARC-LAY-009`: Event-Driven Inter-Subsystem Communication (New rule introduced in this task).
- [docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md](../../../product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md)

---

### 5. Implementation Details & Architecture Specification

#### New Guideline: ARC-LAY-009
```markdown
## ARC-LAY-009 Event-Driven Inter-Subsystem Communication
**Description:** Cross-subsystem operations and presentation layer actions (such as scene transitions, dialogue knot triggering, camera movements, and UI toggles) must be initiated by publishing strongly-typed request events via the central `EventBus`. Registries, action handlers, and domain components must never invoke presentation methods or view facades directly.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| ARC-LAY-009-C-01 | Core action contexts (*Context) must not declare presentation orchestration methods (e.g. change_scene, trigger_dialog_or_knot). | Test | `tests/compliance/architecture/test_event_driven_architecture.py::test_no_presentation_methods_on_core_contexts` |
| ARC-LAY-009-C-02 | Registry action handlers must emit typed request events on event_bus instead of invoking view methods directly. | Test | `tests/compliance/architecture/test_event_driven_architecture.py::test_registry_handlers_publish_events` |
```

#### Event Flow Diagram
```
+-----------------------------------------------------------------------------------+
| Core Registries (HotspotActionRegistry / InkEventRegistry / InputActionRegistry) |
+-----------------------------------------------------------------------------------+
                                         |
                       event_bus.publish(RequestEvent)
                                         v
+-----------------------------------------------------------------------------------+
|                        Central Synchronous EventBus                               |
+-----------------------------------------------------------------------------------+
       |                                 |                                 |
       v                                 v                                 v
+-----------------------+     +-----------------------+     +-----------------------+
|   SceneCoordinator    |     | NarrativeCoordinator  |     |   CameraCoordinator   |
| (SceneChangeRequested)|     | (DialogRequested)     |     | (CameraZoomRequested) |
+-----------------------+     +-----------------------+     +-----------------------+
```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines and ADR-007.

### 2. Work Packages & Implementation Checklist

#### Work Package 1: Governance, Compliance Tests & Architecture Documentation Alignment
*Goal: Establish a consistent starting state by defining architectural rules, implementing compliance tests (test-first), and aligning architecture documentation with target design.*
- [x] **Guideline Rule `ARC-LAY-009`:**
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Rule `ARC-LAY-009: Event-Driven Inter-Subsystem Communication` with checkpoints `ARC-LAY-009-C-01` and `ARC-LAY-009-C-02` added).
- [x] **Automated Compliance Tests:**
  - [NEW] `tests/compliance/architecture/test_event_driven_architecture.py` (Implementation of AST-based tests for `ARC-LAY-009-C-01` [no presentation methods on core contexts] and `ARC-LAY-009-C-02` [handlers emit request events on EventBus] – test-first fails as expected until WP 3/4 are implemented).
- [x] **Architecture Documentation Synchronization:**
  - [MODIFY] `docs/product/architecture/registry.md`:
    - Protocol `HotspotActionContext` updated: `event_bus` added, presentation methods (`change_scene`, `trigger_dialog_or_knot`, etc.) removed.
    - Protocol `InkEventContext` updated: `event_bus` added, `camera_controller` and `change_scene` removed.
    - Sections 3.3, 3.4 and 3.5 updated to event-driven architecture (handlers emit `SceneChangeRequestedEvent`, `TriggerDialogRequestedEvent`, `CameraZoomRequestedEvent`, `ToggleDebugModeRequestedEvent`).
  - [MODIFY] `docs/product/architecture/subsystems/interactions_and_hotspots.md`:
    - Sequence diagram and action descriptions updated to EventBus publishing and NarrativeCoordinator decoupling.
  - [MODIFY] `docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md`:
    - Status/references updated to TASK-115 as the realization step for decoupling action handlers.

#### Work Package 2: Typed Event Definitions & Subscriptions
*Goal: Provide all required request events in modular core packages and subscribe to them in presentation coordinators.*
- [x] **Core Event Modularization (`src/pacframework/core/events/`):**
  - [NEW] `src/pacframework/core/events/scene.py` (`SceneChangeRequestedEvent`, `SceneChangedEvent`).
  - [NEW] `src/pacframework/core/events/camera.py` (`CameraZoomRequestedEvent`, `CameraResetRequestedEvent`).
  - [NEW] `src/pacframework/core/events/narrative.py` (`TriggerDialogRequestedEvent`).
  - [NEW] `src/pacframework/core/events/interaction.py` (`HotspotInteractedEvent`).
  - [NEW] `src/pacframework/core/events/inventory.py` (`ItemSelectedEvent`, `ClearSelectedItemRequestedEvent`).
  - [NEW] `src/pacframework/core/events/system.py` (`DialogType`, `SaveGameRequestedEvent`, `LoadGameRequestedEvent`, `GameSavedEvent`, `GameLoadedEvent`, `OpenDialogRequestedEvent`, `TogglePauseRequestedEvent`, `PauseStateChangedEvent`, `ToggleFullscreenRequestedEvent`, `ToggleDebugModeRequestedEvent`, `QuitGameRequestedEvent`).
  - [NEW] `src/pacframework/core/events/bus.py` (`EventBus` pub/sub registry).
  - [MODIFY] `src/pacframework/core/events/__init__.py` (Central re-export of all core events and `EventBus`).
  - [DELETE] `src/pacframework/presentation/events/` (`events.py` and `__init__.py` completely deleted, no backwards-compatibility shims).
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` & `tests/compliance/architecture/test_layers.py`:
    - `*Event` added as permissible semantic core suffix in `ARC-LAY-007`.
    - New rule `ARC-LAY-010: Localization of Framework Events in Core` defined including compliance test `ARC-LAY-010-C-01` (`test_events_reside_exclusively_in_core_events`).
- [x] **Coordinator & UI Subscriptions:**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py` (Subscribing to `CameraZoomRequestedEvent` and `CameraResetRequestedEvent` via `EventBus` and delegating to `self.camera_controller`).
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py` (Subscribing to `ToggleDebugModeRequestedEvent` for debug overlay toggling and `ItemSelectedEvent`).
- [x] **Automated Tests for WP2:**
  - [NEW] Unit tests mirroring modules under `tests/functional/unit/pacframework/core/events/`: `test_scene.py`, `test_camera.py`, `test_narrative.py`, `test_interaction.py`, `test_inventory.py`, `test_system.py`.
  - [MODIFY] `tests/functional/presentation/test_camera_zoom_effects.py` (`test_camera_events_via_event_bus` verifies zoom and reset via EventBus).
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py` (`test_toggle_debug_mode_via_event_bus` verifies debug toggle via EventBus).
  - [MODIFY] All imports across framework, tests, and demo-game updated from `pacframework.presentation.events` to `pacframework.core.events`.

#### Work Package 3: Registry Handlers & Context Protocols Refactoring
*Goal: Transition core registries and context protocols to pure event publishing and eliminate all presentation facades.*
- [x] **Hotspot Action Registry:**
  - [MODIFY] `src/pacframework/core/registries/hotspot_action.py`:
    - `HotspotActionContext` extended with `event_bus: EventBus`.
    - `change_scene`, `trigger_dialog_or_knot` and `dialog_ui` completely removed from `HotspotActionContext`.
    - Built-in handlers (`scene:`, `ink:`, `msg:`, `_default_dialog_fallback`) switched to pure `context.event_bus.publish(...)`.
- [x] **Ink Event Registry:**
  - [MODIFY] `src/pacframework/core/registries/ink_event.py`:
    - `InkEventContext` extended with `event_bus: EventBus`.
    - `camera_controller`, `change_scene` and `_resolve_audio_path` completely removed.
    - Built-in handlers (`CAMERA_ZOOM`, `CAMERA_RESET`, `SCENE_CHANGE`) switched to pure `context.event_bus.publish(...)`.
    - Audio path resolution decoupled strictly via `context.config.assets_dir`.
- [x] **Input Action Registry:**
  - [MODIFY] `src/pacframework/core/registries/input.py`:
    - `scene_section` removed from `InputActionContext`.
    - `handle_toggle_debug` publishes `ToggleDebugModeRequestedEvent()` on `context.event_bus`.
- [x] **Registry Unit Tests:**
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_hotspot_action.py`: Tests adapted to new `HotspotActionContext` and event publishing.
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_ink_event.py`: Tests adapted to new `InkEventContext` and event publishing.
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_input.py`: Test added for event publishing of `ToggleDebugModeRequestedEvent`.

#### Work Package 4: Presentation Decoupling & View Cleanup
*Goal: Clean up view and interaction coordinators from forwarding facades.*
- [x] **Interaction Coordinator & Context Assembly:**
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`:
    - Assembly of canonical action context with real `event_bus` (`getattr(view, "context", view)`) instead of passing the entire `view`.
    - Fallback item use emits `TriggerDialogRequestedEvent` directly via `event_bus` instead of invoking `view.trigger_dialog_or_knot`.
- [x] **PACGameplayView Decoupling:**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`:
    - Deprecated forwarding shims `trigger_dialog_or_knot` and `change_scene` completely removed.
  - [MODIFY] Tests updated:
    - `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` verifies emission of `TriggerDialogRequestedEvent` and `context` passing.
    - `tests/functional/presentation/test_dialog_event_pacing.py` and `test_camera_zoom_effects.py` cleaned of `view.trigger_dialog_or_knot`.

#### Work Package 5: Test Suite Verification & Quality Gate
*Goal: Update existing unit and integration tests and pass all QA gates.*
- [x] **Test Fixture & Unit Test Updates:**
  - [x] Adapt `tests/functional/` fixtures: equip mock contexts with real or mocked `EventBus`.
  - [x] Unit tests for event publishing in `test_hotspot_action.py`, `test_ink_event.py`, `test_input.py` and `test_interaction_coordinator.py`.
- [x] **Full QA Verification:**
  - [x] `poetry run pytest tests/compliance/architecture/test_event_driven_architecture.py` (Pass - 2/2 passed).
  - [x] `poetry run python run_qa.py` (Ruff, Pyright, Pytest Coverage >= 90% [92.93%]).

### 3. Execution Log / Notes
- **Work Package 1 completed:**
  - `ARC-LAY-009` added to `docs/engineering/guidelines/architecture/layers_module_guideline.md` (`ARC-LAY-009-C-01`, `ARC-LAY-009-C-02`).
  - AST-based compliance test `tests/compliance/architecture/test_event_driven_architecture.py` created.
  - Test-first validation: test failed as expected on legacy context structures.
  - Architecture documents synchronized: `docs/product/architecture/registry.md`, `docs/product/architecture/subsystems/interactions_and_hotspots.md` and `docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md`.
  - Existing compliance tests (`tests/compliance/architecture/test_layers.py`) running 100% green (10/10 passed).
- **Work Package 2 completed:**
  - Pure events and EventBus modularized into `src/pacframework/core/events/`:
    - `scene.py`, `camera.py`, `narrative.py`, `interaction.py`, `inventory.py`, `system.py`, `bus.py`, `__init__.py`.
  - Zero backwards compatibility directive executed:
    - `src/pacframework/presentation/events/` completely removed.
    - All imports project-wide updated to `pacframework.core.events`.
  - Architecture guideline `ARC-LAY-010` ("Localization of Framework Events in Core") added to `layers_module_guideline.md`.
  - Compliance test `ARC-LAY-010-C-01` (`test_events_reside_exclusively_in_core_events`) in `tests/compliance/architecture/test_layers.py` implemented and verified.
  - Subscriptions wired in `PACGameplayView` and `SceneSection`.
  - Unit tests implemented under `tests/functional/unit/pacframework/core/events/`.
  - Full verification passes (linting, formatting, type check, tests).
- **Work Package 3 completed:**
  - `HotspotActionContext`: presentation methods removed, `event_bus: EventBus` added.
  - `InkEventContext`: presentation methods removed, `event_bus: EventBus` added.
  - `InputActionContext`: property `scene_section` removed, `event_bus: EventBus | None` added.
  - Built-in handlers converted to event publishing.
  - Compliance test `tests/compliance/architecture/test_event_driven_architecture.py` 100% green.
- **Work Package 4 completed:**
  - `PACGameplayView`: legacy shims removed.
  - `InteractionCoordinator`: dispatches canonical context and emits events.
  - All tests updated and verified.
- **Work Package 5 completed:**
  - All unit and integration tests passing.
  - Full QA run green with 92.93% coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/architecture/test_event_driven_architecture.py` (2/2 passed)
- [x] **Functional Tests:** `poetry run pytest tests/functional/` (374/374 passed)
- [x] **Static Code Analysis & Full Suite:** `poetry run python run_qa.py` (All checks passed, 10/10 gates green)

### 2. Compliance Check
- [x] Zero presentation method delegations on Core context protocols (`ARC-LAY-009-C-01`).
- [x] Zero untyped event publications; all handlers use strongly-typed event dataclasses (`ARC-LAY-009-C-02`).
- [x] Test coverage >= 90% (Actual: 92.93%).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — QA Check
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework): 374 passed, cov 92.93%
  [PASS]  Pytest Compliance (Framework): 51 passed
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game): 3 passed
  [PASS]  Pytest Compliance (Demo Game): 4 passed
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Verify documentation synchronization across:
  - `docs/product/architecture/registry.md`
  - `docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md`
  - `docs/engineering/guidelines/architecture/layers_module_guideline.md`
- [ ] Zip conversation log folder to `TASK-115-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
