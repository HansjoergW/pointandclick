---
id: TASK-113
title: Extract HUD Hover and Bar Visibility Logic into HUDVisibilityController
type: task
status: planned
task_type: REFACTORING
description: Decouple top menu bar and bottom inventory bar visibility zones and mouse motion handling from PACGameplayView.on_mouse_motion into a dedicated controller.
tags: [task, refactoring, presentation, hud, ui, input, architecture]
conversation_id: "2e7fe33b-3dc8-4464-9092-e2cb85f97653"
references:
  requirement: null
  bug_report: null
  adr: ARC-ADR-008-GAME-CONTEXT-AND-ENVIRONMENT-BUILDER
---

# TASK-113: Extract HUD Hover and Bar Visibility Logic into HUDVisibilityController

## metadata
- **Status:** PLANNED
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
`PACGameplayView.on_mouse_motion` contains hardcoded trigger zone calculations (`top_trigger_y`, `top_hide_y`, `bot_trigger_y`, `bot_hide_y`) to auto-toggle the visibility (`enabled`) of the top `menu_ui` and bottom `inventory_ui` bars based on virtual pointer coordinates and active dialogue state. The goal is to encapsulate this logic in a focused `HUDVisibilityController` (under `pacframework.presentation.ui`), allowing `PACGameplayView.on_mouse_motion` to remain lean and testable in isolation.

### 2. Functional & Technical Acceptance Criteria
- [ ] `HUDVisibilityController` exists under `src/pacframework/presentation/ui/hud_visibility_controller.py`.
- [ ] Calculation of trigger zones, edge thresholds, and dialog suppression is handled within `HUDVisibilityController.update_visibility(virt_x, virt_y, ...)` or `on_mouse_motion(...)`.
- [ ] `PACGameplayView.on_mouse_motion` delegates HUD bar toggling directly to the new controller.
- [ ] Unit tests thoroughly verify menu bar showing/hiding, inventory bar showing/hiding, and dialog suppression behavior.
- [ ] Pyright type checking and 90%+ code coverage are maintained.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:** None.
- **Interface & API Changes:** `HUDVisibilityController` initialized with references to `menu_ui`, `inventory_ui`, `dialog_ui`, and virtual dimensions.
- **Design Decisions & Patterns:** Separation of UI edge-hover logic from generic View event dispatching.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation / UI**
  - [NEW] `src/pacframework/presentation/ui/hud_visibility_controller.py`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/presentation/ui/test_hud_visibility_controller.py`
  - [MODIFY] `tests/functional/presentation/views/test_gameplay_view.py`

### 3. Execution Log / Notes
- To be filled during implementation.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py` (Formatting, Ruff Linting, Pyright Type Checking, Pytest Coverage >= 90%).

### 2. Compliance Check
- [ ] Zero positional arguments enforced.

### 3. Test & Verification Output
```bash
# To be filled during QA
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-113-logs.zip`.
- [ ] Update metadata and archive task.
