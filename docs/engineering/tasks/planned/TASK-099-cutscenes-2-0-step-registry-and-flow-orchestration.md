---
id: TASK-099
title: Cutscenes 2.0 - Cutscene Step Registry, Parallel/Sequential Flow Execution and State Machine Architecture
type: task
status: planned
task_type: REFACTORING
description: Modernize the cutscene system into Cutscenes 2.0 with a decoupled CutsceneStepRegistry, state-machine execution flow, and support for parallel/sequential step orchestration.
tags: [task, cutscenes, registry, state-machine, narrative, refactoring]
conversation_id: "94e50578-3be3-4a4b-90a4-0ad6f64d07d3"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-099: Cutscenes 2.0 - Cutscene Step Registry, Parallel/Sequential Flow Execution and State Machine Architecture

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
  - **Design & Thought Log:** [TASK-099-thoughts.md](../../../scratch/TASK-099-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-099-logs.zip](./TASK-099-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Upgrade the cutscene execution engine from a hardcoded `match step:` sequence to **Cutscenes 2.0**:
1. **Modular CutsceneStepRegistry:** Decouple step handlers from `CutsceneRunner` into `pacframework.core.registries.cutscene` using the central registry architecture so game projects can define custom actions without modifying engine core.
2. **Parallel & Sequential Execution Flow:** Support composite steps (e.g., `SequentialGroup` and `ParallelGroup` where multiple characters move or camera zooms simultaneously while sound plays).
3. **State Machine Architecture:** Re-architect `CutsceneRunner` from an ad-hoc index-pointer to a clean State Machine (IDLE, RUNNING_STEPS, WAITING_FOR_ASYNC, PAUSED, COMPLETED).

### 2. Functional & Technical Acceptance Criteria
- [ ] **`CutsceneStepRegistry` in `pacframework.core.registries.cutscene`:**
  - Base handler protocol `StepHandler[TStep]` with `execute(*, step: TStep, context: CutsceneContext) -> None`.
  - Registration mechanism `register_cutscene_step(step_type: str, handler: StepHandler)` and `@register_cutscene_step(...)` decorator.
  - Replaces the 8-case `match step:` in `cutscene_runner.py`.
- [ ] **Parallel and Sequential Step Flows:**
  - Support `SequentialGroup` and `ParallelGroup` step definitions in scene schemas and runtime models.
  - Parallel steps complete when all child branches report completion.
  - Support explicit completion/wait flags for async steps (e.g. `camera_zoom` with `wait: true` to block execution until target zoom level is reached).
- [ ] **State Machine Lifecycle:**
  - Explicit cutscene state transitions (`IDLE` -> `RUNNING` -> `PAUSED` / `WAITING` -> `FINISHED`).
  - Safe cancel/skip support (`skip_cutscene()` or fast-forward).
- [ ] **Schema & Asset Compatibility:**
  - Scene schema updated to support composite parallel cutscene blocks while maintaining JSON/YAML validation.
- [ ] **Architecture Documentation Synchronization:**
  - Update `docs/product/architecture/registry.md` with `CutsceneStepRegistry` specification and usage examples.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Registry Location:** `pacframework.core.registries.cutscene` (singleton `cutscene_step_registry` and helper `register_cutscene_step`).
- **Registry Pattern:** `CutsceneStepRegistry` pre-populated with standard framework steps (`walk_to`, `pause`, `resume`, `face`, `dialog`, `zoom`, `reset_zoom`).
- **Composite Pattern:** Composite steps implement the same execution interface as atomic steps.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed
- *(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] `poetry run python run_qa.py`

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation logs to `TASK-099-logs.zip`.
- [ ] Update `Execution Logs Archive` link in metadata.
- [ ] User manual review and commit.
