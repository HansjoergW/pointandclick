---
id: TASK-153
title: Provide Headless Arcade GUI Test Fixtures and Expand Arcade 3.x GUI Guidance
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: Address efficiency hotspots from Task 146/148/150 by providing canonical headless window fixtures for arcade.gui in test conftest and documenting verified Arcade 3.x GUI usage patterns in the arcade-guide skill.
tags: [task, arcade, arcade-gui, testing, fixtures, headless, arcade-guide, developer-experience]
conversation_id: "5cd7c35e-80ff-4f76-b3fe-b38abf955e17"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-153: Provide Headless Arcade GUI Test Fixtures and Expand Arcade 3.x GUI Guidance

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `59dd77c5-ec91-4fbc-a4e1-a724b99c76e4`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-153-logs.zip](./TASK-153-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Resolve the two largest root causes of failed commands identified in TASK-146, TASK-148, and TASK-150:
1. Provide a reusable, robust headless `arcade.gui.UIManager` / `arcade.Window` fixture in `tests/conftest.py` so unit tests never fail with `RuntimeError: No window is active` or `NoneType has no attribute 'object_space'`.
2. Expand the `arcade-guide` skill with verified reference examples and cheat-sheets for `arcade.gui` widgets in Arcade 3.3.3 (`UIManager`, `UIAnchorLayout`, `UIBoxLayout`, `UIInputText`, `UIFlatButton`, event handling and styling).

### 2. Functional & Technical Acceptance Criteria
- [x] Implement a canonical pytest fixture in `tests/conftest.py` (e.g. `gui_manager` / `headless_gui_window`) that mocks or provisions an Arcade window and OpenGL context suitable for headless `arcade.gui` testing without window popups.
- [x] Refactor existing GUI tests (such as `test_scene_picker_dialog.py`) to utilize the shared fixture, eliminating brittle local mock duplication.
- [x] Expand `.agents/skills/arcade-guide/SKILL.md` and reference documentation with a dedicated `arcade.gui (Arcade 3.3.3)` section detailing:
  - Layout containers (`UIAnchorLayout`, `UIBoxLayout`, `UIGridLayout`)
  - Widgets (`UIFlatButton`, `UIInputText`, `UILabel`)
  - Event hooks (`on_click`, callbacks)
  - Testing best practices for headless CI runs
- [x] Verify that `inspect_arcade.py` can cleanly introspect GUI widgets without errors.
- [x] Pass full project QA check: `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Packages:**
  - **WP1: Canonical Headless GUI Test Fixtures**
    - Target: `tests/conftest.py`
      - Implement `@pytest.fixture(scope="session") def headless_arcade_window() -> Generator[arcade.Window, None, None]` creating an invisible window (`visible=False, width=800, height=600`) and closing on teardown.
      - Implement `@pytest.fixture def gui_manager(headless_arcade_window: arcade.Window) -> Generator[arcade.gui.UIManager, None, None]` instantiating an enabled `UIManager(window=headless_arcade_window)` and calling `.clear()` / `.disable()` on teardown.
    - Target: `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`
      - Refactor tests to utilize `gui_manager` fixture where realistic UI manager interactions or event dispatching are tested.
  - **WP2: Arcade Guide Skill GUI Expansion**
    - Target: `.agents/skills/arcade-guide/references/gui_and_widgets.md`
      - Add concrete section on headless testing with `UIManager` and pytest fixture patterns.
      - Document `UIInputText` text updates, `UIOnChangeEvent`, layout nesting (`UIAnchorLayout` wrapping `UIBoxLayout`), and event callback signatures.
    - Target: `.agents/skills/arcade-guide/SKILL.md`
      - Ensure GUI section and reference links accurately reflect the expanded guide topics.
  - **WP3: Verification & QA Gate**
    - Run targeted tests: `poetry run pytest tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`.
    - Run full QA check: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source / Skill Changes
- [x] `.agents/skills/arcade-guide/SKILL.md`
- [x] `.agents/skills/arcade-guide/references/gui_and_widgets.md`

#### Test Code Changes
- [x] `tests/conftest.py`
- [x] `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py`

### 3. Execution Log / Notes
- Created canonical `tests/conftest.py` containing session-scoped `headless_arcade_window` and function-scoped `gui_manager` fixtures.
- Refactored `test_dialog_mouse_release_and_resize` in `tests/functional/unit/pacframework/editor/ui/dialogs/test_scene_picker_dialog.py` to use `gui_manager`.
- Expanded `.agents/skills/arcade-guide/references/gui_and_widgets.md` with programmatic event dispatching patterns (`UIOnChangeEvent`, `UIOnClickEvent`) and canonical headless fixture guidance.
- Updated `.agents/skills/arcade-guide/SKILL.md` reference index.
- Synchronized test codebase index (`test_index.json`).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Static Code Analysis & Tests:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All headless tests pass without opening visible windows or failing on missing OpenGL contexts.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (71.42s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-153-logs.zip`.
- [ ] Update `Execution Logs Archive` metadata.
- [ ] Archive completed task.
