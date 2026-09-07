---
id: TASK-103
title: Implement Keybinding and Input Action Registry
type: task
status: planned
task_type: REFACTORING
description: Decouple keyboard input branching (F5, F9, F3, F11, ESC) from gameplay_view.py into a configurable KeybindingRegistry supporting custom bindings and remapping.
tags: [task, input, keybindings, registry, shortcuts, refactoring]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-103: Implement Keybinding and Input Action Registry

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
  - **Design & Thought Log:** [TASK-103-thoughts.md](../../../scratch/TASK-103-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-103-logs.zip](./TASK-103-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Replace hardcoded key checks (`symbol == arcade.key.F5`, `F9`, `F3`, `F11`, `ESCAPE`) in `GameplayView.on_key_press` with a configurable `InputActionRegistry` located in `pacframework.core.registries.input` mapping logical action IDs (`quick_save`, `quick_load`, `debug_overlay`, `toggle_fullscreen`, `pause_menu`) to key codes and modifiers.

### 2. Functional & Technical Acceptance Criteria
- [ ] **`InputActionRegistry` in `pacframework.core.registries.input`:**
  - Map logical input action string -> `arcade.key` symbol (with optional modifier mask).
  - Support registering callbacks or emitting input events via `register_input_action(...)` and `@register_input_action(...)`.
- [ ] **Config-Driven Defaults:**
  - Default keybindings specified in `game_config.yaml` under `controls:` or `keybindings:`.
- [ ] **Clean Decoupling:**
  - Remove direct key comparisons from `GameplayView.on_key_press`.
- [ ] **Architecture Documentation Synchronization:**
  - Update `docs/product/architecture/registry.md` with `InputActionRegistry` specification and usage examples.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Registry Location:** `pacframework.core.registries.input` (singleton `input_action_registry` and helper `register_input_action`).

---

## II. HOW (Implementation Log)
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-103-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
