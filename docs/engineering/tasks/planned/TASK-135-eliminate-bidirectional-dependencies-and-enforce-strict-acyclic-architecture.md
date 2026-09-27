---
id: TASK-135
title: Eliminate Remaining Bidirectional Module Dependencies and Enforce Strict Acyclic Architecture
type: task
status: planned
task_type: REFACTORING
description: Decouple remaining bidirectional module dependencies across core and presentation layers, promoting true submodules or introducing protocols/events, and activate the strict blocking QA gate for ARC-LAY-014.
tags: [task, architecture, acyclic-dependencies, bidirectional-dependencies, decoupling, compliance, refactoring]
conversation_id: "13b4cff5-25ec-41b1-b404-0ccd8044b9f9"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-135: Eliminate Remaining Bidirectional Module Dependencies and Enforce Strict Acyclic Architecture

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `13b4cff5-25ec-41b1-b404-0ccd8044b9f9`
  - **Design & Thought Log:** [TASK-135-thoughts.md](../../../scratch/TASK-135-thoughts.md)
  - **Execution Logs Archive:** [TASK-135-logs.zip](./TASK-135-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
In TASK-134, the submodule encapsulation pattern (`<main>_<subpart>.py`) was defined, and compliance check `ARC-LAY-014` was introduced in warning mode to audit bidirectional dependencies. Analysis revealed only 6 remaining bidirectional module pairs in the codebase (outside the newly relocated `gameplay_view_render_pipeline`):
1. `core.navigation.controllers.base` <-> `core.scene.entities`
2. `core.navigation.controllers.destination` <-> `core.scene.entities`
3. `presentation.commands.base` <-> `presentation.views.gameplay_view`
4. `presentation.coordinators.save_load_coordinator` <-> `presentation.views.gameplay_view`
5. `presentation.coordinators.scene_coordinator` <-> `presentation.views.gameplay_view`
6. `presentation.coordinators.viewport_coordinator` <-> `presentation.views.gameplay_view`

The goal of this task is to systematically resolve each remaining bidirectional relationship (via protocols, event-based decoupling, or designating pure internal helpers as submodules), and to **sharpen `ARC-LAY-014` from a warning to a strict, blocking QA gate** that halts builds on any illegal circular dependency.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Core Layer Decoupling (WP1):**
  - `core.navigation.controllers.base` and `core.navigation.controllers.destination` no longer depend on `core.scene.entities` cyclically (extract navigable entity protocol).
- [ ] **Command & View Decoupling (WP2):**
  - `presentation.commands.base` no longer imports `presentation.views.gameplay_view` (CommandContext decoupled from concrete view).
- [ ] **Viewport Coordinator Decoupling (WP3):**
  - `presentation.coordinators.viewport_coordinator` no longer imports or takes `PACGameplayView`, receiving specialized parameters (`window`, `config`, `camera_controller`, `virtual_width`, `virtual_height`).
- [ ] **Scene Coordinator Decoupling (WP4):**
  - `presentation.coordinators.scene_coordinator` no longer imports or takes `PACGameplayView`, operating on `GameContext`/`PresentationContext` and delegating section asset updates reactively via `SceneChangedEvent`.
- [ ] **Save/Load Coordinator Decoupling (WP5):**
  - `presentation.coordinators.save_load_coordinator` no longer imports or takes `PACGameplayView`, reading state from `GameContext`, opening dialogs via `PresentationContext`, and capturing thumbnails via callback or window handle.
- [ ] **Strict Compliance Gate Activation (WP6):**
  - `tests/compliance/architecture/test_submodule_encapsulation.py` fails strictly on any bidirectional dependency outside of `<main>` <-> `<main>_<subpart>`. All allowlists/warnings eliminated.
- [ ] **QA Gate & Index Sync:**
  - `code_index.json` and `test_index.json` are synchronized and `poetry run python run_qa.py` passes cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Work Package Breakdown (One WP per Bidirectional Connection)

##### WP1: Decouple Navigation Controllers <-> Scene Entities
- **Problem:**
  1. `core.navigation.controllers.base` and `destination.py` import `MovingEntity` from `core.scene.entities` under `TYPE_CHECKING` to type the `entity` parameter in `update()` and `set_destination()`.
  2. `core.scene.entities` directly imports `DestinationMovementController` from `core.navigation.controllers.destination` in `_create_default_destination_controller()`.
- **Solution:**
  1. Define `NavigableEntity` protocol in `pacframework.core.navigation.protocols` containing only the minimal attributes required by controllers (`x`, `y`, `speed`, `scale`, `current_scale`, `radius`, `paused`, `facing_angle`, `anim_time`). Both `base.py` and `destination.py` type `entity: NavigableEntity` and completely eliminate the `MovingEntity` import.
  2. In `core.scene.entities`, eliminate the direct import of `DestinationMovementController` by relying exclusively on `movement_registry.create(type_name="destination")` (or injecting the controller).
  3. Result: `navigation` layer has zero dependencies on `scene`, establishing a strict downward dependency flow (`scene` -> `navigation`).
- **Source Files:**
  - `src/pacframework/core/navigation/protocols.py` (New protocol `NavigableEntity`)
  - `src/pacframework/core/navigation/controllers/base.py` (Type `entity: NavigableEntity`, remove `MovingEntity` import)
  - `src/pacframework/core/navigation/controllers/destination.py` (Type `entity: NavigableEntity`, remove `MovingEntity` import)
  - `src/pacframework/core/scene/entities.py` (Remove `DestinationMovementController` import, resolve via `movement_registry`)
- **Test Files:**
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`
  - `tests/functional/unit/pacframework/core/navigation/controllers/test_destination.py`
  - `tests/functional/unit/pacframework/core/scene/test_entities.py`

##### WP2: Decouple CommandContext <-> GameplayView via Events
- **Problem:** `CommandContext` in `presentation/commands/base.py` imports `PACGameplayView` exclusively because of two remaining direct view calls:
  1. `QuitGameCommand`: `context.view.window.close()`
  2. `CloseModalDialogCommand`: `context.view.ui_manager.pop_modal()`
- **Solution:**
  1. Use event-driven architecture for both commands:
     - `QuitGameCommand` publishes existing `QuitGameRequestedEvent` on `context.event_bus`. `WindowLifecycleCoordinator` subscribes to it and executes `window.close()`.
     - Introduce `CloseDialogRequestedEvent` in `src/pacframework/core/events/system.py`. `CloseModalDialogCommand` publishes this event; the modal/UI manager or coordinator subscribes and executes `ui_manager.pop_modal()`.
  2. Remove `view: PACGameplayView` and its import from `CommandContext` in `presentation/commands/base.py`.
- **Source Files:**
  - `src/pacframework/core/events/system.py` (Add `CloseDialogRequestedEvent`)
  - `src/pacframework/core/events/__init__.py`
  - `src/pacframework/presentation/commands/base.py` (Remove `view` parameter and `PACGameplayView` import)
  - `src/pacframework/presentation/commands/gameplay_control_commands.py` (Publish `QuitGameRequestedEvent`)
  - `src/pacframework/presentation/commands/save_load_commands.py` (Publish `CloseDialogRequestedEvent`)
  - `src/pacframework/presentation/coordinators/window_coordinator.py` (Handle `QuitGameRequestedEvent`)
  - `src/pacframework/presentation/views/gameplay_view.py` (Update `CommandContext` instantiation)
- **Test Files:**
  - `tests/functional/unit/pacframework/presentation/commands/test_base.py`
  - `tests/functional/unit/pacframework/presentation/commands/test_gameplay_control_commands.py`
  - `tests/functional/unit/pacframework/presentation/commands/test_save_load_commands.py`

##### WP3: Decouple GameplayViewportCoordinator <-> GameplayView
- **Problem:** `GameplayViewportCoordinator` takes `view: PACGameplayView` in `__init__` to read `config`, `window`, and `camera_controller`.
- **Solution:** Update `GameplayViewportCoordinator.__init__` to accept explicit keyword-only dependencies:
  `window: arcade.Window | None, config: PACGameConfig, camera_controller: CameraController, virtual_width: int, virtual_height: int`. Remove import of `PACGameplayView`.
- **Source Files:**
  - `src/pacframework/presentation/coordinators/viewport_coordinator.py`
  - `src/pacframework/presentation/views/gameplay_view.py`
- **Test Files:**
  - `tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`

##### WP4: Decouple SceneTransitionCoordinator <-> GameplayView
- **Problem:** `SceneTransitionCoordinator` takes `view: PACGameplayView` in `__init__` and directly mutates `view.player`, `view.camera_controller`, `view.cutscene_runner`, and calls `view.scene_section._update_scene_assets()`.
- **Solution:**
  1. Pass `GameContext` and `PresentationContext` (or specific subsystem references) instead of `view`.
  2. Make `SceneSection` subscribe to `SceneChangedEvent` on the `EventBus` to update its assets reactively, eliminating direct cross-component mutation.
  3. Remove import of `PACGameplayView` from `scene_coordinator.py`.
- **Source Files:**
  - `src/pacframework/presentation/coordinators/scene_coordinator.py`
  - `src/pacframework/presentation/ui/scene_section.py`
  - `src/pacframework/presentation/views/gameplay_view.py`
- **Test Files:**
  - `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`
  - `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`

##### WP5: Decouple SaveLoadCoordinator <-> GameplayView
- **Problem:** `SaveLoadCoordinator` takes `view: PACGameplayView` to access `scene_manager`, `config`, `ink_runner`, `player`, `inventory`, `save_manager`, `ui_manager`, and calls `view.on_draw()` to capture thumbnails.
- **Solution:**
  1. Access game state from `GameContext` and UI manager from `PresentationContext`.
  2. Provide a callable thumbnail capturer (`capture_thumbnail: Callable[[], bytes | None]`) or pass `window: arcade.Window | None` directly.
  3. Remove import of `PACGameplayView` from `save_load_coordinator.py`.
- **Source Files:**
  - `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - `src/pacframework/presentation/views/gameplay_view.py`
- **Test Files:**
  - `tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`

##### WP6: Activate Strict Compliance Gate on ARC-LAY-014 & QA Gate
- **Problem:** `ARC-LAY-014` in `test_submodule_encapsulation.py` is currently running in warning mode.
- **Solution:** Convert warning mode to strict assertion failure (`pytest.fail`). Any bidirectional dependency outside of `<main>` <-> `<main>_<subpart>` fails the QA gate. Synchronize `code_index.json` and `test_index.json`, then run `run_qa.py`.
- **Source Files:**
  - `tests/compliance/architecture/test_submodule_encapsulation.py`
  - `docs/product/architecture/code_index.json`
  - `docs/product/architecture/test_index.json`
- **Verification Command:** `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **WP1: Core Decoupling (Navigation <-> Scene Entities)**
  - [NEW] `src/pacframework/core/navigation/protocols.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/base.py`
  - [MODIFY] `src/pacframework/core/navigation/controllers/destination.py`
  - [MODIFY] `src/pacframework/core/scene/entities.py`
- [ ] **WP2: Command Decoupling (CommandContext <-> GameplayView via Events)**
  - [NEW/MODIFY] `src/pacframework/core/events/system.py`
  - [MODIFY] `src/pacframework/core/events/__init__.py`
  - [MODIFY] `src/pacframework/presentation/commands/base.py`
  - [MODIFY] `src/pacframework/presentation/commands/gameplay_control_commands.py`
  - [MODIFY] `src/pacframework/presentation/commands/save_load_commands.py`
  - [MODIFY] `src/pacframework/presentation/coordinators/window_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **WP3: Viewport Coordinator Decoupling**
  - [MODIFY] `src/pacframework/presentation/coordinators/viewport_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **WP4: Scene Coordinator Decoupling**
  - [MODIFY] `src/pacframework/presentation/coordinators/scene_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **WP5: Save/Load Coordinator Decoupling**
  - [MODIFY] `src/pacframework/presentation/coordinators/save_load_coordinator.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
- [ ] **WP6: Strict Compliance Gate**
  - [MODIFY] `tests/compliance/architecture/test_submodule_encapsulation.py`
  - [MODIFY] `docs/product/architecture/code_index.json`
  - [MODIFY] `docs/product/architecture/test_index.json`

#### Test Code Changes (New & Modified Tests)
- [ ] **WP1 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/navigation/controllers/test_base.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/navigation/controllers/test_destination.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/scene/test_entities.py`
- [ ] **WP2 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_base.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_gameplay_control_commands.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/commands/test_save_load_commands.py`
- [ ] **WP3 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`
- [ ] **WP4 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`
- [ ] **WP5 Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`
- [ ] **WP6 Compliance Tests**
  - [MODIFY] `tests/compliance/architecture/test_submodule_encapsulation.py`

### 3. Execution Log / Notes
<!-- Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding -->

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **WP1 Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/core/navigation/controllers/ tests/functional/unit/pacframework/core/scene/test_entities.py`
- [ ] **WP2 Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/commands/`
- [ ] **WP3 Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/coordinators/test_viewport_coordinator.py`
- [ ] **WP4 Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py tests/functional/unit/pacframework/presentation/ui/test_scene_section.py`
- [ ] **WP5 Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/coordinators/test_save_load_coordinator.py`
- [ ] **WP6 Compliance Test:** `poetry run pytest tests/compliance/architecture/test_submodule_encapsulation.py`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero bidirectional imports outside of `<main>` <-> `<main>_<subpart>` in the entire `src/pacframework/`.
- [ ] All tests pass with >90% coverage.

### 3. Test & Verification Output
```bash
# Output will be captured here upon QA execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-135-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
