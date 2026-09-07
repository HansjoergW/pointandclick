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
Refactor hotspot action execution (`GameplayView._execute_hotspot_action`) from an 8-branch `if-elif` chain into a modular `HotspotActionRegistry` located in `pacframework.core.registries.hotspot` with prefix handlers (`cutscene:`, `ink:`, `change_scene:`, `audio:`, and default dialog fallback).

### 2. Functional & Technical Acceptance Criteria
- [ ] **`HotspotActionRegistry` in `pacframework.core.registries.hotspot`:**
  - Support registering prefix handlers via `register_hotspot_action(prefix: str, handler: ActionHandler)` and `@register_hotspot_action(...)` decorator.
  - Fallback handler support for untyped plain dialog text.
- [ ] **Built-in Handlers:**
  - Modularize `CutsceneActionHandler`, `InkActionHandler`, `SceneTransitionActionHandler`, `AudioActionHandler`.
- [ ] **Clean Decoupling from `GameplayView`:**
  - Remove all inline `startswith("cutscene:")` string checks from `gameplay_view.py`.
- [ ] **Architecture Documentation Synchronization:**
  - Update `docs/product/architecture/registry.md` with `HotspotActionRegistry` specification and usage examples.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Registry Location:** `pacframework.core.registries.hotspot` (singleton `hotspot_action_registry` and helper `register_hotspot_action`).
- **Handler Signature:** Keyword-only arguments `(*, action_payload: str, context: Any)`.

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
