---
id: TASK-101
title: Implement Hotspot Action Dispatcher and Prefix Registry
type: task
status: planned
task_type: REFACTORING
description: Replace hardcoded action prefix if-elif branching in gameplay_view.py with an extensible HotspotActionDispatcher supporting modular handlers.
tags: [task, hotspot, interactions, action-dispatcher, registry, refactoring]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-101: Implement Hotspot Action Dispatcher and Prefix Registry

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
  - **Design & Thought Log:** [TASK-101-thoughts.md](../../../scratch/TASK-101-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-101-logs.zip](./TASK-101-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor hotspot action execution (`GameplayView._execute_hotspot_action`) from an 8-branch `if-elif` chain into a modular `ActionDispatcher` with prefix handlers (`cutscene:`, `ink:`, `change_scene:`, `audio:`, and default dialog fallback).

### 2. Functional & Technical Acceptance Criteria
- [ ] **`ActionDispatcher` Core:**
  - Support registering prefix handlers via `register_prefix(prefix: str, handler: ActionHandler)`.
  - Fallback handler support for untyped plain dialog text.
- [ ] **Built-in Handlers:**
  - Modularize `CutsceneActionHandler`, `InkActionHandler`, `SceneTransitionActionHandler`, `AudioActionHandler`.
- [ ] **Clean Decoupling from `GameplayView`:**
  - Remove all inline `startswith("cutscene:")` string checks from `gameplay_view.py`.

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-101-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
