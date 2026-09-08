---
id: TASK-102
title: Implement Priority UI Manager, Modal Focus Stack and Dual GUI Architecture
type: task
status: IN_PROGRESS
task_type: REFACTORING
description: Replace manual UI section active/enabled checks in gameplay_view.py with a PriorityUIManager managing Z-order, modal focus capture, gameplay pause, and dual support for arcade.gui and custom canvas overlays.
tags: [task, ui, gui, arcade-gui, modal-stack, ui-manager, refactoring]
conversation_id: "d0f81a10-1c21-4eec-820a-0e915b0cab47"
references:
  requirement: null
  bug_report: null
  adr: null
  subsystem: "docs/product/architecture/subsystems/gui.md"
---

# TASK-102: Implement Priority UI Manager, Modal Focus Stack and Dual GUI Architecture

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Subsystem Specification: [docs/product/architecture/subsystems/gui.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/gui.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `d0f81a10-1c21-4eec-820a-0e915b0cab47`
  - **Design & Thought Log:** [TASK-102-thoughts.md](../../../scratch/TASK-102-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-102-logs.zip](./TASK-102-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace the sequential, hardcoded `if self.dialog_ui.active: ... if self.menu_ui.enabled: ... if self.inventory_ui.enabled: ... if hasattr(self, "save_load_dialog") ...` checks across input handling, drawing, hit-testing, and frame updates in `PACGameplayView` with a centralized `PriorityUIManager`.

Establish a unified `UIElementProtocol` supporting:
1. **Dual GUI Subsystem Support:** Seamless integration of both **`arcade.gui`** (Widgets, UIManager) and **Custom Canvas Overlays** (Retro Pixel-Art UI, direct draw routines).
2. **Deterministic Priority Layering (Z-Order):** Elements are rendered and receive input strictly ordered by their `priority` attribute.
3. **Modal Focus Stack & Automatic Gameplay Pause:** Modals (`SaveLoadModalUI`, Pause-Dialoge, Settings) block underlying input and pause gameplay updates (player movement, cutscenes, scenery animations) automatically.

### 2. Design Specification (Design-Freeze)

#### A. Unified UI Element Protocol (`UIElementProtocol`)
Located in `pacframework.presentation.ui.protocols`:
```python
@runtime_checkable
class UIElementProtocol(Protocol):
    """Unified protocol for presentation UI elements, overlays, and arcade.gui adapters."""

    @property
    def priority(self) -> int:
        """Z-Order / Layer priority (higher priority elements are drawn on top and receive input first)."""
        ...

    @property
    def is_visible(self) -> bool:
        """Whether the element is currently visible and should be drawn."""
        ...

    @property
    def is_modal(self) -> bool:
        """Whether the element is modal (captures input and pauses underlying gameplay)."""
        ...

    def update(self, *, delta_time: float) -> None:
        """Update element logic over time."""
        ...

    def on_draw(self) -> None:
        """Draw the element onto the active GUI canvas."""
        ...

    def on_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse click in virtual GUI coordinates. Return True if consumed."""
        ...

    def on_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Handle mouse release in virtual GUI coordinates. Return True if consumed."""
        ...

    def on_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        """Handle mouse motion in virtual GUI coordinates. Return True if consumed."""
        ...

    def on_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Handle keyboard press. Return True if consumed."""
        ...
```

#### B. Priority UI Manager (`PriorityUIManager`)
Located in `pacframework.presentation.ui.manager`:
```python
class PriorityUIManager:
    """Manages UI elements, Z-order layering, modal focus stack, and input dispatching."""

    def __init__(self) -> None:
        self._elements: list[UIElementProtocol] = []
        self._modal_stack: list[UIElementProtocol] = []

    def register_element(self, *, element: UIElementProtocol) -> None:
        """Register a UI element into the manager."""
        ...

    def unregister_element(self, *, element: UIElementProtocol) -> None:
        """Remove a UI element from the manager."""
        ...

    def push_modal(self, *, modal: UIElementProtocol) -> None:
        """Push a modal dialog onto the focus stack."""
        ...

    def pop_modal(self) -> UIElementProtocol | None:
        """Pop the top modal dialog from the focus stack."""
        ...

    def has_active_modal(self) -> bool:
        """Return True if any modal dialog is currently active."""
        ...

    def update(self, *, delta_time: float) -> None:
        """Update registered UI elements."""
        ...

    def draw(self) -> None:
        """Draw all visible UI elements ordered by priority (ascending)."""
        ...

    def dispatch_mouse_press(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        """Dispatch mouse press from top priority to bottom. Stops on modal or True."""
        ...

    def dispatch_mouse_release(self, *, x: float, y: float, button: int, modifiers: int) -> bool:
        ...

    def dispatch_mouse_motion(self, *, x: float, y: float, dx: float, dy: float) -> bool:
        ...

    def dispatch_key_press(self, *, symbol: int, modifiers: int) -> bool:
        """Dispatch key press to active modal or top priority UI elements."""
        ...
```

#### C. `arcade.gui` Adapter (`ArcadeGUIElement`)
Located in `pacframework.presentation.ui.arcade_gui_element`:
- Wraps an `arcade.gui.UIManager` instance.
- Translates `dispatch_mouse_press`, `dispatch_mouse_motion`, `dispatch_key_press` into `arcade.gui.events.UIEvent` objects and dispatches them to widgets.
- Implements `UIElementProtocol` cleanly with configurable `priority` and `is_modal`.

#### D. Migration of Existing UI Components
Update existing presentation components to conform to `UIElementProtocol`:
- `DefaultInventoryUI` (`priority = 100`, `is_modal = False`)
- `DefaultMenuUI` (`priority = 200`, `is_modal = False`)
- `DefaultDialogUI` (`priority = 500`, `is_modal = False` or configurable)
- `SaveLoadModalUI` (`priority = 1000`, `is_modal = True`)

#### E. `PACGameplayView` Integration
- Replace individual UI checks in `PACGameplayView.on_draw`, `on_mouse_press`, `on_mouse_motion`, `on_mouse_release`, and `on_key_press` with calls to `self.ui_manager.dispatch_*`.
- In `PACGameplayView.on_update`: If `self.ui_manager.has_active_modal()`, pause player, cutscenes, and scenery updates, and only update the UI manager.

### 3. Functional & Technical Acceptance Criteria
- [x] **`UIElementProtocol`:**
  - Defined in `pacframework.presentation.ui.protocols` with all input, draw, update, and modal properties.
- [x] **`PriorityUIManager`:**
  - Full implementation in `pacframework.presentation.ui.manager`.
  - Implements registration, Z-ordering, modal stack (`push_modal`, `pop_modal`, `has_active_modal`), input dispatching, and drawing.
- [x] **`ArcadeGUIElement` Adapter:**
  - Implemented in `pacframework.presentation.ui.arcade_gui_element` allowing any `arcade.gui` widget tree to be plugged into `PriorityUIManager`.
- [x] **Refactoring of Built-In UI Components:**
  - `DefaultInventoryUI`, `DefaultMenuUI`, `DefaultDialogUI`, and `SaveLoadModalUI` updated to implement `UIElementProtocol`.
- [x] **`PACGameplayView` Cleanup:**
  - All manual `if self.*_ui.enabled` / `if self.dialog_ui.active` checks replaced by `ui_manager`.
  - Automatic gameplay pausing during active modal states.
- [x] **Architecture Documentation:**
  - `docs/product/architecture/subsystems/gui.md` verified and aligned.
- [x] **Quality Gate & Compliance:**
  - Unit tests in `tests/functional/unit/pacframework/presentation/ui/test_manager.py` and `test_arcade_gui_element.py`.
  - `poetry run python run_qa.py` passes 100% clean.

---

## II. HOW (Implementation Log)

### Architectural & Structural Decisions
1. **Subsystem Architecture Documentation (`docs/product/architecture/subsystems/gui.md`):**
   - Created subsystem specification defining the dual GUI architecture (Direct Canvas vs `arcade.gui.UIManager`), layer Z-ordering hierarchy, modal focus stack management, and sequence diagrams for input routing and modal lifecycle.
2. **Unified UI Protocols (`src/pacframework/presentation/ui/protocols.py`):**
   - Defined `UIElementProtocol` requiring `priority`, `is_visible`, `is_modal`, `update`, `on_draw`, `on_mouse_press`, `on_mouse_release`, `on_mouse_motion`, and `on_key_press`.
   - Updated `InventoryUIProtocol`, `MenuUIProtocol`, and `DialogUIProtocol` to extend `UIElementProtocol`.
3. **Priority UI Manager (`src/pacframework/presentation/ui/manager.py`):**
   - Implemented `PriorityUIManager` providing element registration (`register_element`, `unregister_element`), modal focus stack (`push_modal`, `pop_modal`, `has_active_modal`, `get_top_modal`), priority ascending draw order, and top-down event dispatching with modal capture.
4. **Arcade GUI Adapter (`src/pacframework/presentation/ui/arcade_gui_element.py`):**
   - Created adapter encapsulating `arcade.gui.UIManager`, bridging Arcade GUI widget trees with `UIElementProtocol` event dispatches (`UIMousePressEvent`, `UIMouseReleaseEvent`, `UIMouseMovementEvent`, `UIKeyPressEvent`).
5. **Component Modernization & Presentation Layer Decoupling:**
   - Refactored `DefaultInventoryUI`, `DefaultMenuUI`, `DefaultDialogUI`, and `SaveLoadModalUI` to implement `UIElementProtocol`, removing `arcade.Section` inheritance to avoid rigid coordinate clipping and return explicit booleans for event consumption.
6. **`PACGameplayView` Refactoring:**
   - Injected `PriorityUIManager` into view lifecycle, delegating all overlay rendering (`self.ui_manager.draw()`), update pausing (`self.ui_manager.has_active_modal()`), mouse dispatching (`dispatch_mouse_press`, `dispatch_mouse_release`), and keyboard handling (`dispatch_key_press`).
7. **Test Suite & Compliance Alignment:**
   - Implemented unit tests in `tests/functional/unit/pacframework/presentation/ui/test_manager.py` and `test_arcade_gui_element.py`.
   - Updated parameter encapsulation and keyword-only argument compliance tests for UI event hooks.

---

## III. QA (Validation & Quality Gate)

- [x] **Ruff Formatting (Framework & Demo Game):** PASSED
- [x] **Ruff Linting (Framework & Demo Game):** PASSED
- [x] **Pyright Type Checking (Framework):** PASSED (0 errors, 0 warnings)
- [x] **Pytest Functional Tests (Framework):** 100% PASSED (139 passed)
- [x] **Pytest Compliance Tests (Framework):** 100% PASSED (48 passed)
- [x] **Pytest Functional Tests (Demo Game):** 100% PASSED (3 passed)
- [x] **Pytest Compliance Tests (Demo Game):** 100% PASSED (4 passed)
- [x] **Verification Runner (`poetry run python run_qa.py`):** 100% ALL CHECKS PASSED.

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-102-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
