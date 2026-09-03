---
id: TASK-064
title: Abstract Standard UI Components (Inventory & Menu) for Extensibility
type: task
status: completed
task_type: REFACTORING
description: "Abstract standard presentation UI components (such as Inventory, Dialog, and Menu/Pause overlay) behind clean, extensible protocols and base classes in `pacframework.presentation.ui`. Provide robust d."
tags: [task, refactoring, abstract, standard, ui, components]
conversation_id: cc4043e3-ad2c-411f-9a2e-3dbf04d2505d
---

# TASK-064: Abstract Standard UI Components (Inventory & Menu) for Extensibility

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `cc4043e3-ad2c-411f-9a2e-3dbf04d2505d`
  - **Design & Thought Log:** [TASK-064-thoughts.md](../../../scratch/TASK-064-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-064-logs.zip](./TASK-064-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Abstract standard presentation UI components (such as Inventory, Dialog, and Menu/Pause overlay) behind clean, extensible protocols and base classes in `pacframework.presentation.ui`. Provide robust default implementations in the framework while enabling game developers to seamlessly customize, replace, or extend UI behavior, layouts, and rendering to match distinct IP styles without modifying engine internals.

### 2. Functional & Technical Acceptance Criteria
- [ ] Define abstract `@runtime_checkable` protocols in `pacframework.presentation.ui.protocols` (or `base.py`):
  - `InventoryUIProtocol`: Exposes `selected_item_id`, `on_item_selected`, `get_selected_item()`, `draw()`, `on_mouse_press()`, `on_mouse_motion()`.
  - `MenuUIProtocol`: Exposes `is_open`, `toggle()`, `draw()`, `on_mouse_press()`, `actions: list[MenuAction]`.
  - `DialogUIProtocol`: Exposes `show_dialog()`, `show_choices()`, `is_active`, `advance()`, `draw()`.
- [ ] Introduce a declarative `MenuAction` model (`id`, `label`, `callback`, `enabled_if`) replacing hardcoded menu button strings.
- [ ] Refactor default UI classes (`DefaultInventoryUI`, `DefaultMenuUI`, `DefaultDialogUI` / alias `InventoryUI`, `MenuUI`, `DialogUI`) to provide modular template methods (`draw_background()`, `draw_slot()`, `draw_tooltip()`, `draw_button()`) for easy visual overriding.
- [ ] Introduce a typed `UIContainer` grouping UI subsystems to provide clean dependency injection into `GameplayView` without exploding constructor parameter lists.
- [ ] Decouple `GameplayView` in `src/game/views/gameplay_view.py` so it accepts `ui: UIContainer | None = None` and individual protocols with sensible fallbacks.
- [ ] All existing functional, integration, and UI tests pass with 100% compliance.
- [ ] `run_qa.py` passes all quality gates.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Protocol & Base Layer (`src/pacframework/presentation/ui/protocols.py`):**
  - `@runtime_checkable class InventoryUIProtocol(Protocol)`:
    - Properties: `selected_item_id: str | None`, `is_hovered: bool`
    - Methods: `draw(screen_width: int, screen_height: int) -> None`, `on_mouse_press(...)`, `on_mouse_motion(...)`, `get_selected_item() -> str | None`
  - `@runtime_checkable class MenuUIProtocol(Protocol)`:
    - Properties: `is_open: bool`, `actions: list[MenuAction]`
    - Methods: `draw(screen_width: int, screen_height: int) -> None`, `toggle() -> None`, `on_mouse_press(...)`
  - `@runtime_checkable class DialogUIProtocol(Protocol)`:
    - Properties: `is_active: bool`
    - Methods: `show_dialog(text: str, speaker: str | None = None) -> None`, `advance() -> None`, `draw(screen_width: int, screen_height: int) -> None`
- **Declarative Menu Model (`src/pacframework/presentation/ui/models.py`):**
  ```python
  @dataclass
  class MenuAction:
      id: str
      label: str
      callback: Callable[[], None]
      enabled_if: Callable[[], bool] | None = None
  ```
- **UI Container / Dependency Injection (`src/pacframework/presentation/ui/container.py`):**
  ```python
  @dataclass
  class UIContainer:
      inventory_ui: InventoryUIProtocol
      dialog_ui: DialogUIProtocol
      menu_ui: MenuUIProtocol
  ```
- **Template Method Pattern in Default Implementations:**
  - `DefaultInventoryUI`: Separates hit-testing and event handling from presentation hooks (`draw_background()`, `draw_slots()`, `draw_tooltip()`).
  - `DefaultMenuUI`: Dynamically lays out buttons from `self.actions` and delegates button rendering to `draw_button()`.
  - `DefaultDialogUI`: Separates dialogue advancement/typing timer logic from `draw_box()` and `draw_text()`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines (ARC-LAY-004, ARC-LAY-005, ARC-GAM-004).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: UI Protocols & Abstractions (`src/pacframework/presentation/ui/`)**
  - [NEW] `src/pacframework/presentation/ui/protocols.py` (InventoryUIProtocol, MenuUIProtocol, DialogUIProtocol)
  - [NEW] `src/pacframework/presentation/ui/models.py` (MenuAction)
  - [NEW] `src/pacframework/presentation/ui/container.py` (UIContainer)
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py` (DefaultInventoryUI with draw_background, draw_slot, draw_tooltip hooks)
  - [MODIFY] `src/pacframework/presentation/ui/menu_ui.py` (DefaultMenuUI with configurable MenuAction and draw_button hook)
  - [MODIFY] `src/pacframework/presentation/ui/dialog_ui.py` (DefaultDialogUI implementing DialogUIProtocol)
  - [MODIFY] `src/pacframework/presentation/ui/__init__.py`
- [x] **Component: Game View Injection (`src/game/views/gameplay_view.py`)**
  - [MODIFY] `src/game/views/gameplay_view.py` (Supports UIContainer & typed UI protocols via constructor dependency injection)

#### Test Code Changes
- [x] **Unit & Integration Tests**
  - [NEW] `tests/functional/unit/pacframework/presentation/ui/test_protocols.py`
  - [MODIFY] `tests/functional/unit/game/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- Defined `@runtime_checkable` protocols using property signatures to support both direct class attributes and properties cleanly without Python descriptor conflicts on `arcade.Section` subclasses.
- Fully verified backwards compatibility across all integration and gameplay loop test suites (150 tests green, 0 regressions).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/` (PASSED)
- [x] **Pyright:** `poetry run python -m pyright src/` (PASSED - 0 errors)
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v` (PASSED - 150 passed)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (PASSED)

### 2. Compliance Check
- [x] Framework UI abstractions remain decoupled from concrete game assets.
- [x] Code coverage meets the threshold requirements (>= 90% total, >= 80% per module - 91.37% achieved).

### 3. Test & Verification Output
```
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution (150 passed, 125 warnings in 27.98s)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total: 91.37% > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-064-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
