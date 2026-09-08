---
id: TASK-107
title: Replace About Menu Button with Gameplay Pause Menu Action and Modal Pause Overlay
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Replace the unused 'About' button in the top menu bar with a functional 'Pause' button, supporting i18n translations and toggling game pause via modal overlay or input action.
tags: [task, menu, pause, ui, i18n, modal]
conversation_id: "843614d6-2785-4bd6-be8c-e1f86f10f353"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-107: Replace About Menu Button with Gameplay Pause Menu Action and Modal Pause Overlay

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `843614d6-2785-4bd6-be8c-e1f86f10f353`
  - **Design & Thought Log:** [TASK-107-thoughts.md](../../../scratch/TASK-107-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-107-logs.zip](./TASK-107-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace the `about` menu action and translations with `pause` without dead fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules if applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace the non-functional `About` button in the top menu bar (`DefaultMenuUI`) with a functional `Pause` action (`ui.menu.pause`). Clicking `Pause` (or triggering it via callback/shortcut) pauses the active gameplay updates via a modal pause overlay or state toggle, with full i18n support in English, German, Spanish, and Japanese.

### 2. Functional & Technical Acceptance Criteria
- [x] `DefaultMenuUI` default actions replace `id="about"` with `id="pause"`, localized via `ui.menu.pause` (default: `"Pause"`).
- [x] `DefaultMenuUI.__init__` accepts an optional keyword-only parameter `on_pause: Callable[[], None] | None = None`.
- [x] Clicking the `Pause` menu button triggers `self.on_pause()`.
- [x] `PauseModalUI` is implemented as an overlay component implementing `UIElementProtocol` (`is_modal=True`, `pauses_gameplay=True`, `priority=1000`).
- [x] `PauseModalUI` renders a semi-transparent backdrop with a centered pause banner (`ui.pause.title`), resume instructions (`ui.pause.resume_hint`), and closes/unpauses on click or `[SPACE]` / `[ESC]` / `[P]`.
- [x] In `GameplayView`, `on_pause` is wired to open `PauseModalUI` via `self.ui_manager.push_modal()`.
- [x] `GameplayView.toggle_pause()` toggles the pause state (opens or closes `PauseModalUI`).
- [x] An input action `toggle_pause` (default binding: `"P"`) is registered in `InputActionRegistry` and bound to `context.toggle_pause()`.
- [x] All i18n locale files (`en/ui.yaml`, `de/ui.yaml`, `es/ui.yaml`, `ja/ui.yaml`) replace `ui.menu.about` with `ui.menu.pause`, and add `ui.pause.title` + `ui.pause.resume_hint`:
  - **EN:** `ui.menu.pause: "Pause"`, `ui.pause.title: "GAME PAUSED"`, `ui.pause.resume_hint: "[ Click / SPACE / ESC / P to Resume ]"`
  - **DE:** `ui.menu.pause: "Pause"`, `ui.pause.title: "SPIEL PAUSIERT"`, `ui.pause.resume_hint: "[ Klick / LEERTASTE / ESC / P zum Fortsetzen ]"`
  - **ES:** `ui.menu.pause: "Pausa"`, `ui.pause.title: "JUEGO EN PAUSA"`, `ui.pause.resume_hint: "[ Clic / ESPACIO / ESC / P para Continuar ]"`
  - **JA:** `ui.menu.pause: "一時停止"`, `ui.pause.title: "一時停止中"`, `ui.pause.resume_hint: "[ クリック / スペース / ESC / P で再開 ]"`
- [x] All unit and integration tests are updated to assert `pause` instead of `about`, and test pause overlay display, unpausing, and world-update pausing.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:**
  - `DefaultMenuUI.__init__(*, ..., on_pause: Callable[[], None] | None = None)`
  - `GameplayView.toggle_pause() -> None` and `GameplayView.open_pause_dialog() -> None`
  - `PauseModalUI(UIElementProtocol)` in `pacframework.presentation.ui.pause_dialog`:
    - Properties: `priority=1000`, `is_modal=True`, `pauses_gameplay=True`, `is_visible: bool`, `enabled: bool`
    - Methods: `open()`, `close()`, `on_draw()`, `on_mouse_press()`, `on_key_press()`
  - `InputActionContext` protocol in `input.py` includes `toggle_pause() -> None`
  - Global `input_action_registry` registers `@register_input_action(action_name="toggle_pause", default_binding="P")`
- **i18n Keys:**
  - Remove: `ui.menu.about`
  - Add: `ui.menu.pause`, `ui.pause.title`, `ui.pause.resume_hint`
- **Design Decisions & Patterns:**
  - Utilizes `PriorityUIManager` modal stack (`push_modal` / `pop_modal`) and `pauses_gameplay` check in `GameplayView.on_update()`.
  - Zero-Positional-Arguments strictly enforced (`*`).
  - No legacy shims for `about`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Menu UI & Gameplay View**
  - [MODIFY] [src/pacframework/presentation/ui/menu_ui.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/menu_ui.py)
  - [MODIFY] [src/pacframework/presentation/ui/__init__.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/__init__.py)
  - [MODIFY] [src/pacframework/presentation/views/gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
  - [NEW] [src/pacframework/presentation/ui/pause_dialog.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/ui/pause_dialog.py)
  - [MODIFY] [src/pacframework/core/registries/input.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/registries/input.py)
  - [MODIFY] [pyproject.toml](file:///c:/ieu/projects/pointAndClick/pyproject.toml)
- [x] **Component: Localization**
  - [MODIFY] [demo_game/assets/data/i18n/de/ui.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/i18n/de/ui.yaml)
  - [MODIFY] [demo_game/assets/data/i18n/en/ui.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/i18n/en/ui.yaml)
  - [MODIFY] [demo_game/assets/data/i18n/es/ui.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/i18n/es/ui.yaml)
  - [MODIFY] [demo_game/assets/data/i18n/ja/ui.yaml](file:///c:/ieu/projects/pointAndClick/demo_game/assets/data/i18n/ja/ui.yaml)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] [tests/functional/unit/pacframework/presentation/ui/test_menu_ui.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_menu_ui.py)
  - [NEW] [tests/functional/unit/pacframework/presentation/ui/test_pause_dialog.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/ui/test_pause_dialog.py)
  - [MODIFY] [tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/presentation/views/test_gameplay_view.py)

### 3. Execution Log / Notes
- Replaced the unused `About` button in `DefaultMenuUI` with a localized `Pause` action.
- Added `PauseModalUI` with standard priority 1000, `is_modal=True`, and `pauses_gameplay=True`.
- Wired `GameplayView.toggle_pause()` and `open_pause_dialog()` to push/pop from `PriorityUIManager`.
- Registered `toggle_pause` input action mapped to `P` in `input_action_registry`.
- Replaced `ui.menu.about` with `ui.menu.pause` across all 4 language dictionaries (`de`, `en`, `es`, `ja`) and added pause modal titles/hints.
- Full QA gate passed cleanly without errors.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/presentation/ui/`
- [x] **Full QA Suite:** `poetry run python run_qa.py` (Ruff Format, Ruff Lint, Pyright, Pytest with Coverage)

### 2. Compliance Check
- [x] Layer boundaries are respected (presentation layer decoupled from game assets).
- [x] Test coverage meets threshold (>90%).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - QA Check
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
- [ ] Zip conversation log folder to `TASK-107-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Move task to `docs/engineering/tasks/archive/`.
