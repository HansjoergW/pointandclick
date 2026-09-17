---
id: TASK-115
title: Establish Event-Driven Action Architecture and Decouple Handlers from PACGameplayView
type: task
status: planned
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
- **Status:** PLANNED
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
- [ ] **Architecture Guideline ARC-LAY-009:** Added to `docs/engineering/guidelines/architecture/layers_module_guideline.md` with checkpoints `ARC-LAY-009-C-01` and `ARC-LAY-009-C-02`.
- [ ] **Automated Compliance Tests:** `tests/compliance/architecture/test_event_driven_architecture.py` passes with 0 violations:
  - Asserts that core registries do not define presentation method shims (`change_scene`, `trigger_dialog_or_knot`, etc.).
  - Asserts that handlers publish events on `EventBus` rather than calling presentation methods.
- [ ] **Typed Event Definitions:**
  - `CameraZoomRequestedEvent`, `CameraResetRequestedEvent`, and `ToggleDebugModeRequestedEvent` added to `pacframework.presentation.events.events` (or core equivalent).
  - Existing `SceneChangeRequestedEvent` and `TriggerDialogRequestedEvent` utilized across all registries.
- [ ] **Registry Handlers Refactored:**
  - `HotspotActionRegistry` (in `hotspot_action.py`): Handlers `ink:`, `msg:`, `scene:` publish `TriggerDialogRequestedEvent` and `SceneChangeRequestedEvent` via `event_bus`.
  - `InkEventRegistry` (in `ink_event.py`): Handlers `SCENE_CHANGE`, `CAMERA_ZOOM`, `CAMERA_RESET` publish events via `event_bus`.
  - `InputActionRegistry` (in `input.py`): Debug toggle handler publishes `ToggleDebugModeRequestedEvent`.
- [ ] **Coordinators Subscribed:**
  - `SceneTransitionCoordinator` (or `SceneCoordinator`) handles `SceneChangeRequestedEvent`.
  - `NarrativeCoordinator` handles `TriggerDialogRequestedEvent`.
  - `CameraCoordinator` (or `CameraController`) handles `CameraZoomRequestedEvent` and `CameraResetRequestedEvent`.
  - `SceneSection` handles `ToggleDebugModeRequestedEvent`.
- [ ] **`PACGameplayView` Decoupled:**
  - Forwarding methods `trigger_dialog_or_knot` and `change_scene` removed from `PACGameplayView`.
  - Passing `context=view` replaced with canonical action contexts containing `event_bus`.
- [ ] **Quality Gate:** Full QA suite passes (`poetry run python run_qa.py`) with 0 errors and >=90% test coverage.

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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines and ADR-007.

### 2. Implementation Checklist & Files Changed

#### Phase 1: Governance & Compliance
- [ ] [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Add rule `ARC-LAY-009`).
- [ ] [NEW] `tests/compliance/architecture/test_event_driven_architecture.py` (Implement `ARC-LAY-009-C-01` and `ARC-LAY-009-C-02`).

#### Phase 2: Event Definitions & Subscriptions
- [ ] [MODIFY] `src/pacframework/presentation/events/events.py` (Add `CameraZoomRequestedEvent`, `CameraResetRequestedEvent`, `ToggleDebugModeRequestedEvent`).
- [ ] [MODIFY] `src/pacframework/presentation/coordinators/camera_coordinator.py` (Subscribe to camera events).
- [ ] [MODIFY] `src/pacframework/presentation/ui/scene_section.py` (Subscribe to `ToggleDebugModeRequestedEvent`).

#### Phase 3: Registry Handlers Refactoring
- [ ] [MODIFY] `src/pacframework/core/registries/hotspot_action.py`:
  - Update `HotspotActionContext` to include `event_bus: EventBus`.
  - Remove `change_scene` and `trigger_dialog_or_knot` from context protocol.
  - Refactor `scene:`, `ink:`, `msg:` handlers to call `event_bus.publish(...)`.
- [ ] [MODIFY] `src/pacframework/core/registries/ink_event.py`:
  - Refactor `CAMERA_ZOOM`, `CAMERA_RESET`, `SCENE_CHANGE` handlers to publish events on `context.event_bus`.
  - Remove presentation facades from `InkEventContext`.
- [ ] [MODIFY] `src/pacframework/core/registries/input.py`:
  - Refactor debug toggle handler to publish `ToggleDebugModeRequestedEvent`.
- [ ] [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`:
  - Construct clean action context with `event_bus` instead of passing `view`.
- [ ] [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`:
  - Remove obsolete forwarding shims `trigger_dialog_or_knot` and `change_scene`.

#### Phase 4: Test Suite Updates
- [ ] [MODIFY] `tests/functional/` test fixtures to verify event publication on `EventBus`.

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/architecture/test_event_driven_architecture.py`
- [ ] **Functional Tests:** `poetry run pytest tests/functional/`
- [ ] **Static Code Analysis & Full Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero presentation method delegations on Core context protocols (`ARC-LAY-009-C-01`).
- [ ] Zero untyped event publications; all handlers use strongly-typed event dataclasses (`ARC-LAY-009-C-02`).
- [ ] Test coverage >= 90%.

### 3. Test & Verification Output
```bash
# Output of QA run
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-115-logs.zip`.
- [ ] Update metadata status to COMPLETED.
- [ ] Move task document to `docs/engineering/tasks/archive/`.
