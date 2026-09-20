---
id: TASK-116
title: Introduce PresentationContext to Encapsulate Presentation Dependencies for PACGameplayView
type: task
status: validating
task_type: REFACTORING
description: Encapsulate PriorityUIManager, HUDVisibilityController, and CameraController into a dedicated PresentationContext value container, simplifying PACGameplayView initialization while preserving clean architecture layer boundaries.
tags: [task, presentation, context, refactoring, gameplay-view, clean-architecture]
conversation_id: "de405001-c358-4cda-afb1-1bf6e5dce009"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-116: Introduce PresentationContext to Encapsulate Presentation Dependencies for PACGameplayView

## metadata
- **Status:** COMPLETED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b0ed1841-101c-4a41-9f03-abe98b31202a`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-116-logs.zip](./TASK-116-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `PACGameplayView` receives multiple individual presentation-layer dependencies in its constructor (`ui_manager`, `hud_controller`, `camera_controller`), while all core engine subsystems are already bundled inside `GameContext`. 
Because presentation-level classes cannot be moved into `GameContext` without violating Clean Architecture layer boundaries (Core cannot import Presentation), this task introduces a dedicated `PresentationContext` value object in `pacframework.presentation.context`. This encapsulates all presentation runtime dependencies into a clean two-context signature: `context: GameContext` and `presentation: PresentationContext`.

### 2. Functional & Technical Acceptance Criteria
- [ ] A new dataclass `PresentationContext` is created in `src/pacframework/presentation/context.py` (or similar package location) with keyword-only attributes: `ui_manager: PriorityUIManager`, `hud_controller: HUDVisibilityController`, `camera_controller: CameraController`.
- [ ] `GameEnvironmentBuilder.build()` constructs `PresentationContext` and passes it to `PACGameplayView`.
- [ ] `PACGameplayView.__init__` accepts `*, context: GameContext, presentation: PresentationContext` (or optionally unpacks/exposes them cleanly).
- [ ] Core layer isolation is preserved: `GameContext` remains strictly presentation-agnostic and free of Arcade/UI imports.
- [ ] 100% pass on `poetry run python run_qa.py` with zero regressions and coverage >= 90%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - Create `PresentationContext` dataclass in `src/pacframework/presentation/context.py`:
    ```python
    @dataclass(frozen=True, kw_only=True)
    class PresentationContext:
        ui_manager: PriorityUIManager
        hud_controller: HUDVisibilityController
        camera_controller: CameraController
    ```
- **Interface & API Changes:**
  - `PACGameplayView.__init__` signature simplified to:
    ```python
    def __init__(
        self,
        *,
        context: GameContext,
        presentation: PresentationContext,
    ) -> None:
    ```
  - `GameEnvironmentBuilder.build()` creates `PresentationContext(...)` and returns `PACGameplayView(context=ctx, presentation=presentation_ctx)`.
- **Design Decisions & Patterns:**
  - Preserves Layer Separation: Core layer retains `GameContext`, Presentation layer introduces `PresentationContext`.
  - Simplifies constructor signature while maintaining strict explicit dependency injection.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Presentation Context**
  - [NEW] `src/pacframework/presentation/context.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`
  - [MODIFY] `src/pacframework/builder/environment_builder.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacframework/presentation/test_context.py`
  - [MODIFY] `tests/functional/unit/pacframework/builder/test_environment_builder.py`

### 3. Execution Log / Notes
- Created `PresentationContext` dataclass with `frozen=True, kw_only=True` containing `ui_manager`, `hud_controller`, and `camera_controller`.
- Updated `PACGameplayView.__init__` to accept `*, context: GameContext, presentation: PresentationContext`.
- Kept `self.ui_manager`, `self.hud_controller`, and `self.camera_controller` exposed on `PACGameplayView` from `presentation` for compatibility and direct view operations.
- Updated `GameEnvironmentBuilder.build()` to instantiate `PresentationContext` and pass it to `PACGameplayView`.
- Added unit test `test_context.py` (mirrors `presentation/context.py`) and updated `test_environment_builder.py`.
- Updated architecture documentation (`docs/product/architecture/subsystems/ui_and_inventory.md` and `docs/product/architecture/module_dependencies.md`).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [x] Zero positional arguments enforced (`kw_only=True`).
- [x] Core layer does not import Presentation layer.
- [x] All tests pass.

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
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Update architecture documentation (`module_dependencies.md`, `ui_and_inventory.md`).
- [ ] Zip conversation logs to `TASK-116-logs.zip`.
- [ ] Commit and finalize task.
