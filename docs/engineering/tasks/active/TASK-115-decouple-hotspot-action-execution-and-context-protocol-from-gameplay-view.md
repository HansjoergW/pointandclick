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
- **Status:** IN_PROGRESS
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
*Ziel: Erstellung eines konsistenten Anfangszustands durch Definition der Architekturregel, Implementierung der Compliance-Tests (Test-First) und Synchronisation der Architekturdokumentation mit dem Soll-Zustand.*
- [x] **Guideline Rule `ARC-LAY-009`:**
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` (Regel `ARC-LAY-009: Event-Driven Inter-Subsystem Communication` mit Checkpoints `ARC-LAY-009-C-01` und `ARC-LAY-009-C-02` hinzugefügt).
- [x] **Automated Compliance Tests:**
  - [NEW] `tests/compliance/architecture/test_event_driven_architecture.py` (Implementierung der AST-basierten Tests für `ARC-LAY-009-C-01` [keine Presentation-Methoden auf Core-Kontexten] und `ARC-LAY-009-C-02` [Handler emittieren Request-Events auf EventBus] – Test-First schlägt wie erwartet fehl, bis WP 3/4 umgesetzt sind).
- [x] **Architecture Documentation Synchronization:**
  - [MODIFY] `docs/product/architecture/registry.md`:
    - Protokoll `HotspotActionContext` aktualisiert: `event_bus` hinzugefügt, Presentation-Methoden (`change_scene`, `trigger_dialog_or_knot`, etc.) entfernt.
    - Protokoll `InkEventContext` aktualisiert: `event_bus` hinzugefügt, `camera_controller` und `change_scene` entfernt.
    - Sektion 3.3, 3.4 und 3.5 auf Event-Driven Architecture aktualisiert (Handler emittieren `SceneChangeRequestedEvent`, `TriggerDialogRequestedEvent`, `CameraZoomRequestedEvent`, `ToggleDebugModeRequestedEvent`).
  - [MODIFY] `docs/product/architecture/subsystems/interactions_and_hotspots.md`:
    - Sequenzdiagramm und Aktionsbeschreibungen auf EventBus-Publishing und NarrativeCoordinator-Entkopplung aktualisiert.
  - [MODIFY] `docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md`:
    - Status/Referenzen auf TASK-115 als Realisierungsschritt für die Entkopplung der Action-Handler aktualisiert.

#### Work Package 2: Typed Event Definitions & Subscriptions
*Ziel: Bereitstellung aller benötigten Request-Events in modularen Core-Packages und deren Abonnierung in den Presentation-Koordinatoren.*
- [x] **Core Event Modularization (`src/pacframework/core/events/`):**
  - [NEW] `src/pacframework/core/events/scene.py` (`SceneChangeRequestedEvent`, `SceneChangedEvent`).
  - [NEW] `src/pacframework/core/events/camera.py` (`CameraZoomRequestedEvent`, `CameraResetRequestedEvent`).
  - [NEW] `src/pacframework/core/events/narrative.py` (`TriggerDialogRequestedEvent`).
  - [NEW] `src/pacframework/core/events/interaction.py` (`HotspotInteractedEvent`).
  - [NEW] `src/pacframework/core/events/inventory.py` (`ItemSelectedEvent`, `ClearSelectedItemRequestedEvent`).
  - [NEW] `src/pacframework/core/events/system.py` (`DialogType`, `SaveGameRequestedEvent`, `LoadGameRequestedEvent`, `GameSavedEvent`, `GameLoadedEvent`, `OpenDialogRequestedEvent`, `TogglePauseRequestedEvent`, `PauseStateChangedEvent`, `ToggleFullscreenRequestedEvent`, `ToggleDebugModeRequestedEvent`, `QuitGameRequestedEvent`).
  - [NEW] `src/pacframework/core/events/bus.py` (`EventBus` pub/sub registry).
  - [MODIFY] `src/pacframework/core/events/__init__.py` (Zentraler Re-Export aller Core-Events und des `EventBus`).
  - [DELETE] `src/pacframework/presentation/events/` (`events.py` und `__init__.py` vollständig gelöscht, keine Backwards-Compatibility-Shims).
  - [MODIFY] `docs/engineering/guidelines/architecture/layers_module_guideline.md` & `tests/compliance/architecture/test_layers.py`:
    - `*Event` als zulässiges semantisches Core-Suffix in `ARC-LAY-007` ergänzt.
    - Neue Regel `ARC-LAY-010: Localization of Framework Events in Core` definiert inklusive Compliance-Test `ARC-LAY-010-C-01` (`test_events_reside_exclusively_in_core_events`).
- [x] **Coordinator & UI Subscriptions:**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py` (Abonnieren von `CameraZoomRequestedEvent` und `CameraResetRequestedEvent` über den `EventBus` und Delegieren an `self.camera_controller`).
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py` (Abonnieren von `ToggleDebugModeRequestedEvent` zur Umschaltung des Debug-Overlays sowie `ItemSelectedEvent`).
- [x] **Automated Tests for WP2:**
  - [NEW] Unit-Tests spiegelnd zu den Modulen unter `tests/functional/unit/pacframework/core/events/`: `test_scene.py`, `test_camera.py`, `test_narrative.py`, `test_interaction.py`, `test_inventory.py`, `test_system.py`.
  - [MODIFY] `tests/functional/presentation/test_camera_zoom_effects.py` (`test_camera_events_via_event_bus` verifiziert Zoom und Reset via EventBus).
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py` (`test_toggle_debug_mode_via_event_bus` verifiziert Debug-Umschaltung via EventBus).
  - [MODIFY] Sämtliche Importe im Framework, Tests und Demo-Game von `pacframework.presentation.events` auf `pacframework.core.events` umgestellt.

#### Work Package 3: Registry Handlers & Context Protocols Refactoring
*Ziel: Umstellung der Core-Registries und Context-Protokolle auf reines Event-Publishing und Entfernung aller Presentation-Fassaden.*
- [x] **Hotspot Action Registry:**
  - [MODIFY] `src/pacframework/core/registries/hotspot_action.py`:
    - `HotspotActionContext` um `event_bus: EventBus` erweitert.
    - `change_scene`, `trigger_dialog_or_knot` und `dialog_ui` vollständig aus `HotspotActionContext` entfernt.
    - Built-in Handler (`scene:`, `ink:`, `msg:`, `_default_dialog_fallback`) auf reines `context.event_bus.publish(...)` umgestellt.
- [x] **Ink Event Registry:**
  - [MODIFY] `src/pacframework/core/registries/ink_event.py`:
    - `InkEventContext` um `event_bus: EventBus` erweitert.
    - `camera_controller`, `change_scene` und `_resolve_audio_path` vollständig entfernt.
    - Built-in Handler (`CAMERA_ZOOM`, `CAMERA_RESET`, `SCENE_CHANGE`) auf reines `context.event_bus.publish(...)` umgestellt.
    - Audio-Pfadauflösung rein über `context.config.assets_dir` entkoppelt.
- [x] **Input Action Registry:**
  - [MODIFY] `src/pacframework/core/registries/input.py`:
    - `scene_section` aus `InputActionContext` entfernt.
    - `handle_toggle_debug` publiziert `ToggleDebugModeRequestedEvent()` auf `context.event_bus`.
- [x] **Registry Unit Tests:**
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_hotspot_action.py`: Tests an den neuen `HotspotActionContext` und Event-Publishing angepasst.
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_ink_event.py`: Tests an den neuen `InkEventContext` und Event-Publishing angepasst.
  - [MODIFY] `tests/functional/unit/pacframework/core/registries/test_input.py`: Test für Event-Publishing von `ToggleDebugModeRequestedEvent` hinzugefügt.

#### Work Package 4: Presentation Decoupling & View Cleanup
*Ziel: Bereinigung der View und Interaktions-Koordinatoren von Weiterleitungs-Fassaden.*
- [x] **Interaction Coordinator & Context Assembly:**
  - [MODIFY] `src/pacframework/presentation/coordinators/interaction_coordinator.py`:
    - Erzeugung eines kanonischen Action-Kontexts mit echtem `event_bus` (`getattr(view, "context", view)`) statt Übergabe der gesamten `view`.
    - Fallback-Item-Verwendung publiziert direkt `TriggerDialogRequestedEvent` über `event_bus` statt Aufruf von `view.trigger_dialog_or_knot`.
- [x] **PACGameplayView Decoupling:**
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`:
    - Veraltete Forwarding-Shims `trigger_dialog_or_knot` und `change_scene` vollständig entfernt.
  - [MODIFY] Tests aktualisiert:
    - `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` auf `TriggerDialogRequestedEvent` und `context`-Übergabe umgestellt.
    - `tests/functional/presentation/test_dialog_event_pacing.py` und `test_camera_zoom_effects.py` von `view.trigger_dialog_or_knot` bereinigt.

#### Work Package 5: Test Suite Verification & Quality Gate
*Ziel: Aktualisierung der bestehenden Unit- und Integrationstests und Durchlaufen aller QA-Gates.*
- [x] **Test Fixture & Unit Test Updates:**
  - [x] `tests/functional/` Test-Fixtures anpassen: Mock-Kontexte mit echtem/gemocktem `EventBus` ausstatten.
  - [x] Unit-Tests für die Event-Veröffentlichung in `test_hotspot_action.py`, `test_ink_event.py`, `test_input.py` und `test_interaction_coordinator.py`.
- [x] **Full QA Verification:**
  - [x] `poetry run pytest tests/compliance/architecture/test_event_driven_architecture.py` (Pass - 2/2 passed).
  - [x] `poetry run python run_qa.py` (Ruff, Pyright, Pytest Coverage >= 90% [92.93%]).

### 3. Execution Log / Notes
- **Work Package 1 umgesetzt:**
  - `ARC-LAY-009` in `docs/engineering/guidelines/architecture/layers_module_guideline.md` hinzugefügt (`ARC-LAY-009-C-01`, `ARC-LAY-009-C-02`).
  - AST-basierter Compliance-Test `tests/compliance/architecture/test_event_driven_architecture.py` erstellt.
  - Test-First Validierung: Test schlägt exakt an den erwarteten Stellen fehl (`HotspotActionContext` mit `change_scene`, `trigger_dialog_or_knot`; `InkEventContext` mit `camera_controller`, `change_scene`; Handler-Aufrufe).
  - Architekturdokumente synchronisiert: `docs/product/architecture/registry.md`, `docs/product/architecture/subsystems/interactions_and_hotspots.md` und `docs/product/architecture/adr/ADR-007-event-bus-and-view-decoupling.md`.
  - Bestehende Compliance-Tests (`tests/compliance/architecture/test_layers.py`) laufen weiterhin 100% grün (10/10 passed).
- **Work Package 2 umgesetzt:**
  - Reine Events und EventBus vollständig nach `src/pacframework/core/events/` modularisiert:
    - `scene.py`, `camera.py`, `narrative.py`, `interaction.py`, `inventory.py`, `system.py`, `bus.py`, `__init__.py`.
  - Vorgabe "Zero Backwards Compatibility" umgesetzt:
    - `src/pacframework/presentation/events/` (`events.py` und `__init__.py`) komplett gelöscht.
    - Sämtliche Imports projektweit auf `pacframework.core.events` aktualisiert.
  - Architekturrichtlinie `ARC-LAY-010` ("Localization of Framework Events in Core") in `layers_module_guideline.md` eingefügt.
  - Compliance-Test `ARC-LAY-010-C-01` (`test_events_reside_exclusively_in_core_events`) in `tests/compliance/architecture/test_layers.py` implementiert und verifiziert (verbietet `*Event`-Klassen außerhalb von `core/events/`).
  - Subskriptionen verdrahtet:
    - `PACGameplayView`: abonniert `CameraZoomRequestedEvent` und `CameraResetRequestedEvent`.
    - `SceneSection`: abonniert `ToggleDebugModeRequestedEvent` und `ItemSelectedEvent`.
  - Unit-Tests unter `tests/functional/unit/pacframework/core/events/` implementiert (`test_scene.py`, `test_camera.py`, `test_narrative.py`, `test_interaction.py`, `test_inventory.py`, `test_system.py`, `test_bus.py`).
  - Vollständige Verifikation:
    - `ruff check src tests demo_game`: Pass (0 errors).
    - `ruff format --check src tests demo_game`: Pass (0 errors).
    - `pyright`: Pass (0 errors).
    - `pytest tests/compliance/architecture/test_layers.py`: 11/11 passed (inkl. `ARC-LAY-010-C-01`).
    - `pytest tests/functional/`: 374/374 passed.
- **Work Package 3 umgesetzt:**
  - `HotspotActionContext`: Presentation-Methoden (`change_scene`, `trigger_dialog_or_knot`) und Properties (`dialog_ui`) entfernt, `event_bus: EventBus` hinzugefügt.
  - `InkEventContext`: Presentation-Methoden (`change_scene`, `_resolve_audio_path`) und Properties (`camera_controller`) entfernt, `event_bus: EventBus` hinzugefügt. Audio-Auflösung entkoppelt über `config.assets_dir`.
  - `InputActionContext`: Property `scene_section` entfernt, `event_bus: EventBus | None` hinzugefügt.
  - Built-in Handler umgestellt:
    - `_handle_ink`, `_handle_change_scene`, `_default_dialog_fallback` publizieren rein typisierte Events (`TriggerDialogRequestedEvent`, `SceneChangeRequestedEvent`).
    - `_handle_camera_zoom`, `_handle_camera_reset`, `_handle_change_scene` in `ink_event.py` publizieren `CameraZoomRequestedEvent`, `CameraResetRequestedEvent`, `SceneChangeRequestedEvent`.
    - `handle_toggle_debug` publiziert `ToggleDebugModeRequestedEvent()`.
  - Compliance-Test `tests/compliance/architecture/test_event_driven_architecture.py`: **Beide Checks (`ARC-LAY-009-C-01`, `ARC-LAY-009-C-02`) 100% grün**.
  - Sämtliche betroffenen Registry-Unit-Tests (`test_hotspot_action.py`, `test_ink_event.py`, `test_input.py`) sowie Presentation-Integrationstests (`test_camera_zoom_effects.py`, `test_dialog_event_pacing.py`) aktualisiert und erfolgreich verifiziert.
- **Work Package 4 umgesetzt:**
  - `PACGameplayView`: Forwarding-Methoden `trigger_dialog_or_knot` und `change_scene` vollständig entfernt.
  - `InteractionCoordinator`:
    - Dispatcht an `hotspot_action_registry` mit kanonischem `context` (`getattr(view, "context", view)`) statt `view`.
    - Fallback-Item-Dialog emittiert `TriggerDialogRequestedEvent` über den `event_bus`.
  - Tests aktualisiert und bereinigt:
    - `tests/functional/unit/pacframework/presentation/coordinators/test_interaction_coordinator.py` prüft Veröffentlichung von `TriggerDialogRequestedEvent` und `context`-Übergabe.
    - `tests/functional/presentation/test_dialog_event_pacing.py` und `test_camera_zoom_effects.py` auf `narrative_coordinator` umgestellt.
  - Verifikation:
    - `ruff check src tests`: Pass (0 errors).
    - `ruff format --check src tests`: Pass (0 errors).
    - `pyright`: Pass (0 errors).
    - `pytest tests/compliance/`: 51/51 passed.
- **Work Package 5 umgesetzt:**
  - Sämtliche Unit- und Integrationstests aktualisiert und synchronisiert.
  - Vollständiger QA-Lauf (`poetry run python run_qa.py`): Alle Prüfungen bestanden, Test Coverage bei 92.93% (Soll >= 90%).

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
