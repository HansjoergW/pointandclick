---
id: TASK-126
title: Modularize Moderate Oversized Modules and Eliminate Whitelist Entries
type: task
status: planned
task_type: REFACTORING
description: Deconstruct moderate oversized modules (input.py, inventory_ui.py, geometry.py, scene_section.py, save_load_dialog.py) into balanced, cohesive domain components and reduce them strictly below 400 lines.
tags: [task, refactoring, module-size, code-quality, architecture, decoupling]
conversation_id: "72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-126: Modularize Moderate Oversized Modules and Eliminate Whitelist Entries

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470`
  - **Design & Thought Log:** null
  - **Execution Logs Archive:** [TASK-126-logs.zip](./TASK-126-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Refactor five moderately oversized modules (`input.py`, `inventory_ui.py`, `geometry.py`, `scene_section.py`, and `save_load_dialog.py`) into balanced, granular components adhering to single-responsibility principles. Remove all 5 modules from the whitelist in `tests/compliance/code/test_module_size.py`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Each target module and its newly extracted components strictly contain <= 400 lines of code.
- [ ] Granularity is balanced: Responsibilities are extracted into dedicated, coherent modules rather than arbitrary helper cuts.
  - `src/pacframework/core/registries/input.py`: Separate keybinding resolution / constants (`key_mapping.py`) from action dispatching and registration.
  - `src/pacframework/core/navigation/geometry.py`: Separate `Direction` enum and angles (`direction.py`) and polygon geometric operations (`polygon.py`).
  - `src/pacframework/presentation/ui/inventory_ui.py`: Separate layout / slot math and tooltip rendering.
  - `src/pacframework/presentation/ui/scene_section.py`: Separate debug rendering overlay logic.
  - `src/pacframework/presentation/ui/save_load_dialog.py`: Separate slot item / thumbnail rendering from dialog state management.
- [ ] Public API imports remain stable via package re-exports (`__all__`) where applicable to prevent breaking external consumer code.
- [ ] Whitelist entries for all 5 modules are removed from `KNOWN_OVERSIZED_LEGACY_MODULES` in `tests/compliance/code/test_module_size.py`.
- [ ] All functional tests and compliance tests pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component 1: `input.py` Modularization**
  - Extract `MOD_SHIFT`, `MOD_CTRL`, `MOD_ALT`, `_KEY_NAME_MAP`, and key-code resolution helpers into `pacframework/core/registries/key_mapping.py`.
  - Re-export symbols in `input.py` or `__init__.py`.
- **Component 2: `geometry.py` Modularization**
  - Extract `Direction` and direction parsing/angle math into `pacframework/core/navigation/direction.py`.
  - Retain or extract `Polygon` calculations into focused geometric definitions in `geometry.py`.
- **Component 3: `inventory_ui.py` Modularization**
  - Extract inventory slot layout calculation and tooltip presentation into dedicated UI helpers.
- **Component 4: `scene_section.py` Modularization**
  - Extract debug overlay drawing (walkbox outlines, hotspot bounds, polygon nodes) into a dedicated debug renderer component.
- **Component 5: `save_load_dialog.py` Modularization**
  - Extract save-slot entry / list card rendering into a dedicated view item component.
- **Target Files & Work Packages:**
  - WP1: Core Registries & Geometry (`input.py`, `geometry.py`)
  - WP2: Presentation UI (`inventory_ui.py`, `scene_section.py`, `save_load_dialog.py`)
  - WP3: Whitelist & Index update (`test_module_size.py`, `code_index.json`, `test_index.json`)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Input Registry**
  - [NEW] `src/pacframework/core/registries/key_mapping.py`
  - [MODIFY] `src/pacframework/core/registries/input.py`
- [ ] **Component: Navigation Geometry**
  - [NEW] `src/pacframework/core/navigation/direction.py`
  - [MODIFY] `src/pacframework/core/navigation/geometry.py`
- [ ] **Component: Presentation UI**
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/scene_section.py`
  - [MODIFY] `src/pacframework/presentation/ui/save_load_dialog.py`

#### Test Code Changes
- [ ] **Compliance & Unit Tests**
  - [MODIFY] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/`
- [ ] **Compliance Checks:** `poetry run pytest tests/compliance/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All target modules <= 400 lines.
- [ ] Whitelist entries removed.
- [ ] Test coverage maintained >= 90%.

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-126-logs.zip`.
- [ ] Update metadata.
- [ ] Commit and archive task file.
