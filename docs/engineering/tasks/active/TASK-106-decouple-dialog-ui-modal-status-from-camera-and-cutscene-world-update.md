---
id: TASK-106
title: Decouple Dialog UI Modal Status from Camera and Cutscene World Update
type: task
status: in_progress
task_type: BUG_FIX
description: Fix camera zoom freezing during cutscene dialogues by decoupling dialogue modal focus from background world/camera/cutscene updates.
tags: [task, bugfix, cutscenes, camera, ui, modal, dialog]
conversation_id: "f72ce274-2c0d-49e1-92f4-caaae3948bb6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-106: Decouple Dialog UI Modal Status from Camera and Cutscene World Update

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** BUG_FIX
- **References:**
  - Requirement: None
  - Bug Report: User report regarding camera zoom failing to interpolate during `talk_to_old_man` cutscene in `room_street`.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `f72ce274-2c0d-49e1-92f4-caaae3948bb6`
  - **Design & Thought Log:** [TASK-106-thoughts.md](../../../scratch/TASK-106-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-106-logs.zip](./TASK-106-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly adjust or differentiate modal states without legacy fallbacks.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming symbols if applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
When a dialogue is triggered during a cutscene (such as talking to the Old Man in `room_street`), camera zoom transitions stop updating because `DefaultDialogUI` is flagged as `is_modal = True`, causing `GameplayView.on_update()` to return early via `if self.ui_manager.has_active_modal(): return`. The goal is to ensure camera zoom, cutscene progression, and relevant world updates continue smoothly while dialogues are open, without breaking the modal pause behavior intended for dialogs like Save/Load or Pause menus.

### 2. Functional & Technical Acceptance Criteria
- [ ] **UIElementProtocol & Implementations:**
  - `UIElementProtocol` defines a new property: `pauses_gameplay: bool` (defaulting to `False` or implemented cleanly across UI elements).
  - System modals (`SaveLoadModalUI`, Pause menu dialogs, future settings modals) return `pauses_gameplay = True`.
  - Narrative dialog overlays (`DefaultDialogUI`) return `is_modal = True` (to retain exclusive input focus/click handling), but `pauses_gameplay = False`.
  - `ArcadeGUIElement` adapter exposes `pauses_gameplay: bool = False` (configurable in `__init__`).
- [ ] **PriorityUIManager Query:**
  - `PriorityUIManager.has_gameplay_pausing_modal() -> bool` checks whether any currently active/visible modal element on the modal stack or among registered elements has `pauses_gameplay == True`.
  - Retains existing `has_active_modal() -> bool` for input focus determination.
- [ ] **GameplayView Execution:**
  - In `GameplayView.on_update()`, replace `if self.ui_manager.has_active_modal(): return` with `if self.ui_manager.has_gameplay_pausing_modal(): return`.
  - When narrative dialogues (`DefaultDialogUI`) are open, camera interpolation (`camera_controller.update()`) and `cutscene_runner.update()` continue executing uninterrupted.
  - When system modals (`SaveLoadModalUI`) are open, all world updates, camera movements, entity updates, and playtime timers remain paused.
- [ ] **Test & Quality Gate:**
  - Unit tests added in `tests/functional/unit/pacframework/presentation/ui/` covering `pauses_gameplay` across `DefaultDialogUI`, `SaveLoadModalUI`, `ArcadeGUIElement`, and `PriorityUIManager.has_gameplay_pausing_modal()`.
  - Verification that camera zoom interpolates during active dialogs.
  - All QA checks pass: `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Interface Extension in `pacframework.presentation.ui.protocols.UIElementProtocol`:**
  ```python
  @property
  def pauses_gameplay(self) -> bool:
      """Whether this element pauses background gameplay updates (movement, timers, camera) when visible."""
      ...
  ```
- **Classification Matrix:**
  | UI Component | `is_modal` | `pauses_gameplay` | Rationale |
  |---|---|---|---|
  | `SaveLoadModalUI` | `True` | `True` | System dialog: blocks input AND pauses world execution. |
  | `DefaultDialogUI` | `True` | `False` | Narrative overlay: captures click advance, but world/camera/cutscene must continue. |
  | `DefaultInventoryUI` | `False` | `False` | Standard HUD element. |
  | `DefaultMenuUI` | `False` | `False` | Standard HUD element. |
  | `ArcadeGUIElement` | Configurable (`bool`) | Configurable (`bool`) | Generic adapter; defaults to `is_modal=False`, `pauses_gameplay=False`. |
- **UIManager Query:**
  ```python
  def has_gameplay_pausing_modal(self) -> bool:
      if any(getattr(modal, "pauses_gameplay", False) and modal.is_visible for modal in reversed(self._modal_stack)):
          return True
      return any(getattr(el, "pauses_gameplay", False) and el.is_modal and el.is_visible for el in self._elements)
  ```
- **Lifecycle in `GameplayView.on_update`:**
  ```python
  self.ui_manager.update(delta_time=delta_time)
  if self.ui_manager.has_gameplay_pausing_modal():
      return
  ```

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Presentation / UI Protocols**
  - [MODIFY] [protocols.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/protocols.py): Added `pauses_gameplay: bool` property to `UIElementProtocol`.
- [x] **Component: Presentation / UI Elements**
  - [MODIFY] [dialog_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/dialog_ui.py): Implemented `pauses_gameplay = False` on `DefaultDialogUI`.
  - [MODIFY] [save_load_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/save_load_dialog.py): Implemented `pauses_gameplay = True` on `SaveLoadModalUI`.
  - [MODIFY] [arcade_gui_element.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/arcade_gui_element.py): Added `pauses_gameplay: bool = False` param & property on `ArcadeGUIElement`.
  - [MODIFY] [inventory_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/inventory_ui.py): Implemented `pauses_gameplay = False` on `DefaultInventoryUI`.
  - [MODIFY] [menu_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/menu_ui.py): Implemented `pauses_gameplay = False` on `DefaultMenuUI`.
- [x] **Component: Presentation / UI Manager & GameplayView**
  - [MODIFY] [manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/manager.py): Added `has_gameplay_pausing_modal() -> bool` on `PriorityUIManager`.
  - [MODIFY] [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py): Replaced `has_active_modal()` check in `on_update()` with `has_gameplay_pausing_modal()`.

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [test_protocols.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_protocols.py): Added assertions for `pauses_gameplay` across UI instances.
  - [MODIFY] [test_dialog_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_dialog_ui.py): Added assertions for `is_modal` and `pauses_gameplay`.
  - [MODIFY] [test_save_load_dialog.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_save_load_dialog.py): Added assertions for `is_modal` and `pauses_gameplay`.
  - [MODIFY] [test_arcade_gui_element.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_arcade_gui_element.py): Added assertions for `pauses_gameplay` initialization and modification.
  - [MODIFY] [test_manager.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_manager.py): Added `MockUIElement.pauses_gameplay` and test `test_has_gameplay_pausing_modal`.
- [x] **Integration Tests**
  - [MODIFY] [test_gameplay_loop.py](file:///c:/ieu/projects/pointAndClick/tests/functional/integration/game/views/test_gameplay_loop.py): Added integration scenario test `test_camera_zoom_interpolates_during_dialogue`.

### 3. Execution Log / Notes
- `has_gameplay_pausing_modal()` cleanly checks both elements pushed on the modal stack and registered elements flagged as modal with `pauses_gameplay == True`.
- `DefaultDialogUI` remains modal (`is_modal == True`), ensuring user clicks exclusively advance the dialogue text and cannot trigger underlying scene hotspots.
- In `GameplayView.on_update()`, `self.camera_controller.update(dt=delta_time)` and `self.cutscene_runner.update(delta_time=delta_time)` continue to tick smoothly while dialogue is open.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py` (Passed with 100% checks green)

### 2. Compliance Check
- [x] Layer boundaries respected (Presentation UI elements cleanly implement Protocol).
- [x] Test coverage meets framework requirements (>90%).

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
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-106-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task and archive.
