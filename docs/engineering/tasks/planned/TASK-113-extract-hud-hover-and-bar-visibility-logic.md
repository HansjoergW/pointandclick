---
id: TASK-113
title: Decouple UI Components, HUD Visibility, and Item Selection from PACGameplayView
type: task
status: ready_to_implement
task_type: REFACTORING
description: Decouple dialog_ui, inventory_ui, menu_ui, and modal dialogs from direct PACGameplayView coupling, introduce ItemSelectedEvent for reactive item selection, and encapsulate HUD edge-hover visibility into HUDVisibilityController.
tags: [task, refactoring, presentation, hud, ui, input, architecture, event-bus, inventory]
conversation_id: "2e7fe33b-3dc8-4464-9092-e2cb85f97653"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
---

# TASK-113: Decouple UI Components, HUD Visibility, and Item Selection from PACGameplayView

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
  - **Design & Thought Log:** [TASK-113-thoughts.md](../../../scratch/TASK-113-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-113-logs.zip](./TASK-113-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
`PACGameplayView` currently holds direct instance references and constructor parameters for `dialog_ui`, `inventory_ui`, `menu_ui`, `save_load_dialog`, and `pause_dialog`. In addition, `PACGameplayView` manually acts as a callback middleman connecting `inventory_ui.get_selected_item` to `scene_section.get_selected_item`, and its `on_mouse_motion` contains hardcoded edge-hover visibility logic for the menu and inventory bars (`top_trigger_y`, `bot_trigger_y`, and dialog active checks).

The goal of this refactoring is:
1. **Encapsulate HUD edge-hover & bar visibility:**
   - Move edge-hover detection and visibility toggling for the top menu bar and bottom inventory bar into a dedicated `HUDVisibilityController` (`pacframework.presentation.ui.hud_visibility_controller`).
2. **Event-Driven Item Selection (`ItemSelectedEvent`):**
   - Introduce `ItemSelectedEvent` on the `EventBus`.
   - When the user selects or deselects an item in `inventory_ui`, it publishes `ItemSelectedEvent(item_id=...)`.
   - `scene_section` (or `InteractionCoordinator`) subscribes to `ItemSelectedEvent` and tracks the currently selected item reactively.
   - Eliminate the manual callback coupling `self.scene_section.get_selected_item = self.inventory_ui.get_selected_item` in `PACGameplayView`.
3. **Radically decouple UI components from `PACGameplayView`:**
   - Remove direct instance attributes `self.dialog_ui`, `self.inventory_ui`, `self.menu_ui`, `self.save_load_dialog`, and `self.pause_dialog` from `PACGameplayView`.
   - `PACGameplayView` interacts exclusively with `self.ui_manager: PriorityUIManager` and its specialized coordinators (`NarrativeCoordinator`, `SaveLoadCoordinator`, etc.).
   - `NarrativeCoordinator` accesses `dialog_ui` directly via dependency injection or via `ui_manager`.
   - `SaveLoadCoordinator` manages `save_load_dialog` directly via dependency injection.
   - Pause handling (`_handle_toggle_pause`) uses `pause_dialog` managed through coordinator/ui_manager rather than a direct view attribute.
   - Streamline `PACGameplayView.__init__` parameters by passing `ui_manager: PriorityUIManager` and `hud_controller: HUDVisibilityController` (wired via `GameEnvironmentBuilder`).

### 2. Functional & Technical Acceptance Criteria
- [ ] `ItemSelectedEvent(item_id: str | None)` is defined in `pacframework.presentation.events`.
- [ ] `inventory_ui` publishes `ItemSelectedEvent` when item selection changes.
- [ ] `scene_section` subscribes to `ItemSelectedEvent` and uses the reactive `selected_item_id` for hotspot interactions.
- [ ] The callback assignment `self.scene_section.get_selected_item = self.inventory_ui.get_selected_item` is completely eliminated.
- [ ] `HUDVisibilityController` exists under `src/pacframework/presentation/ui/hud_visibility_controller.py`.
- [ ] `HUDVisibilityController.on_mouse_motion(x, y, dx, dy)` encapsulates top/bottom trigger zones and dialog active checks.
- [ ] `PACGameplayView` no longer imports or stores `dialog_ui`, `inventory_ui`, `menu_ui`, `save_load_dialog`, or `pause_dialog` as instance variables.
- [ ] `PACGameplayView.on_mouse_motion` only transforms physical mouse coordinates to virtual GUI coordinates and delegates to `hud_controller.on_mouse_motion` and `ui_manager.dispatch_mouse_motion`.
- [ ] `GameEnvironmentBuilder` wires UI components into `ui_manager`, `HUDVisibilityController`, and coordinators accordingly.
- [ ] Unit tests thoroughly verify `ItemSelectedEvent`, `HUDVisibilityController`, and `PACGameplayView` without direct UI bar dependencies.
- [ ] Pyright type checking and 90%+ code coverage are maintained across all affected presentation modules.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - `pacframework.presentation.events`: Add `@dataclass(frozen=True, kw_only=True) class ItemSelectedEvent(EngineEvent): item_id: str | None`.
- **Interface & API Changes:**
  - `HUDVisibilityController` initialized with keyword-only arguments: `menu_ui`, `inventory_ui`, `is_dialog_active_fn`, and `virtual_height`.
  - `PACGameplayView.__init__` parameter list simplified: removes `ui_container`, `save_load_dialog`, and `pause_dialog`; accepts `ui_manager` and `hud_controller`.
  - `NarrativeCoordinator` accepts `dialog_ui` directly.
  - `SaveLoadCoordinator` accepts `save_load_dialog` directly.
- **Design Decisions & Patterns:**
  - Strict clean architecture and reactive event-driven pub/sub.
  - Presentation View acts purely as a shell for lifecycle, camera projection, and top-level event routing, while UI state is governed by UI components, coordinators, and the EventBus.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation / Events & UI**
  - [MODIFY] `src/pacframework/presentation/events.py` (add `ItemSelectedEvent`)
  - [NEW] `src/pacframework/presentation/ui/hud_visibility_controller.py`
  - [MODIFY] `src/pacframework/presentation/ui/__init__.py`
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py` (publish `ItemSelectedEvent`)
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py` (subscribe to `ItemSelectedEvent`, remove `get_selected_item` callback dependency)
  - [MODIFY] `src/pacframework/presentation/coordinators/narrative_coordinator.py` (wire `dialog_ui` directly)
  - [MODIFY] `src/pacframework/presentation/coordinators/save_load_coordinator.py` (wire `save_load_dialog` directly)
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py` (remove direct UI references, delegate `on_mouse_motion`, remove callback shims)
  - [MODIFY] `src/pacframework/builder/environment_builder.py` (wire UI components into coordinators, controllers, and view)

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/presentation/ui/test_hud_visibility_controller.py`
  - [MODIFY] `tests/functional/presentation/ui/test_inventory_ui.py`
  - [MODIFY] `tests/functional/presentation/ui/test_scene_section.py`
  - [MODIFY] `tests/functional/presentation/views/test_gameplay_view.py`
  - [MODIFY] `tests/functional/presentation/coordinators/test_narrative_coordinator.py`
  - [MODIFY] `tests/functional/presentation/coordinators/test_save_load_coordinator.py`
  - [MODIFY] `tests/functional/builder/test_environment_builder.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.
- [ ] No direct UI widget couplings remain in `PACGameplayView`.
- [ ] `ItemSelectedEvent` replaces callback wiring.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving

### 1. Architecture & Domain Documentation Synchronization
- [ ] Update `docs/product/architecture/subsystems/ui_and_inventory.md`: Reflect complete decoupling of UI components from `PACGameplayView`, `ItemSelectedEvent` for reactive selection, and `HUDVisibilityController`.
- [ ] Update `docs/product/architecture/subsystems/gui.md`: Update Section 8 to reflect that `HUDVisibilityController` manages edge-hover completely and `PACGameplayView` acts only as a pure router.
- [ ] Update `docs/product/architecture/module_dependencies.md`: Update class diagrams and dependency arrows (`PACGameplayView` -> `PriorityUIManager` / `HUDVisibilityController` instead of individual UI components; `ItemSelectedEvent` pub/sub).

### 2. Task Archiving
- [ ] Zip conversation log folder to `TASK-113-logs.zip`.
- [ ] Update metadata and archive task.
