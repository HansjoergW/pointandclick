---
id: TASK-102
title: Implement Priority UI Manager and Modal Focus Stack
type: task
status: planned
task_type: REFACTORING
description: Replace manual UI section active/enabled checks in gameplay_view.py with a PriorityUIManager managing Z-order, modal focus capture, and input dispatching.
tags: [task, ui, arcade-section, modal-stack, ui-manager, refactoring]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-102: Implement Priority UI Manager and Modal Focus Stack

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `94e50578-3be3-4a4b-90a4-0ad6f64d07d3`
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
Replace the sequential, hardcoded `if self.dialog_ui.active: ... if self.menu_ui.enabled: ... if self.inventory_ui.enabled: ...` checks across input handling, drawing, and hit-testing in `GameplayView` with a centralized `UIManager` / `UISectionStack`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **`UIManager` / `UISectionStack`:**
  - Manages UI sections based on priority / Z-order and modal state (`is_modal`, `blocks_gameplay`, `blocks_input`).
  - Supports pushing and popping modal dialogs (Save/Load, Settings, Confirmation Prompts).
- [ ] **Unified Input Routing:**
  - Forward mouse and keyboard events from top-priority to lowest-priority UI section; stop propagation when handled or modal.
- [ ] **Gameplay Pause on Modals:**
  - Automatically pause game updates (animations, movement, audio ducking) when a modal dialog is active.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-102-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
