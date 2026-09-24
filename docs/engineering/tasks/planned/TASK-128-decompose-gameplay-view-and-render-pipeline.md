---
id: TASK-128
title: Decompose GameplayView into Focused Coordinators and Render Pipeline
type: task
status: planned
task_type: REFACTORING
description: Decompose gameplay_view.py into focused coordinator/render pipeline delegates and reduce gameplay_view module size strictly below 400 lines.
tags: [task, refactoring, gameplay-view, presentation, view-coordinators, render-pipeline]
conversation_id: "72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-128: Decompose GameplayView into Focused Coordinators and Render Pipeline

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
  - **Execution Logs Archive:** [TASK-128-logs.zip](./TASK-128-logs.zip) (Created during archiving)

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
Decompose `src/pacframework/presentation/views/gameplay_view.py` (470 lines) by extracting residual orchestration responsibilities (render pass composition, window resize/viewport management, and input event routing delegation) into dedicated coordinators. Reduce `gameplay_view.py` strictly below 400 lines and remove it from the compliance whitelist.

### 2. Functional & Technical Acceptance Criteria
- [ ] `gameplay_view.py` strictly adheres to `<= 400` lines of code.
- [ ] Granular balance: Rather than moving arbitrary helper functions, extract distinct presentation lifecycle duties:
  - Viewport & resize handling (screen-to-world projection, camera resize hooks).
  - Render pipeline orchestration (layer ordering: background, entities, foreground, parallax, UI overlays).
- [ ] GameplayView retains its role as the top-level Arcade View orchestrator, delegating cleanly to existing coordinators (`SceneCoordinator`, `NarrativeCoordinator`, `InputCoordinator`).
- [ ] Whitelist entry for `src/pacframework/presentation/views/gameplay_view.py` is removed from `tests/compliance/code/test_module_size.py`.
- [ ] Full test suite passes without regressions (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition:**
  - `pacframework/presentation/coordinators/render_pipeline.py`: Orchestrates multi-pass rendering and camera application.
  - `pacframework/presentation/views/gameplay_view.py`: Slim Arcade View dispatching lifecycle calls (`on_draw`, `on_update`, `on_key_press`, etc.) to coordinators.
- **Target Files & Work Packages:**
  - WP1: Identify and extract drawing/rendering orchestration into presentation delegates.
  - WP2: Streamline `gameplay_view.py`.
  - WP3: Update compliance tests and whitelist.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Presentation Layer**
  - [NEW/MODIFY] `src/pacframework/presentation/coordinators/`
  - [MODIFY] `src/pacframework/presentation/views/gameplay_view.py`

#### Test Code Changes
- [ ] **Compliance & View Tests**
  - [MODIFY] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/presentation/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Target module <= 400 lines.
- [ ] Whitelist entry removed.

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-128-logs.zip`.
- [ ] Update metadata and archive task file.
