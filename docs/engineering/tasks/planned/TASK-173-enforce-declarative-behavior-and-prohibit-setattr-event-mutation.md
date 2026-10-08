---
id: TASK-173
title: enforce-declarative-behavior-and-prohibit-setattr-event-mutation
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Enforce declarative engine behavior overrides, update AGENTS.md guardrails against runtime event mutation, and introduce AST compliance check prohibiting object.__setattr__ in production code."
tags: [task, harness_optimization, compliance, ast, agents-constitution, immutability, architecture]
---

# TASK-173: Enforce Declarative Behavior and Prohibit Runtime Event Mutation

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Constitution: [.agents/AGENTS.md](../../../../.agents/AGENTS.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-005`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
  - **Design & Thought Log:** [TASK-173-thoughts.md](../../../scratch/TASK-173-thoughts.md)
  - **Execution Logs Archive:** [TASK-173-logs.zip](./TASK-173-logs.zip)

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
During feature development (such as scene isolation in TASK-171), agents sometimes resort to runtime monkey-patching or `object.__setattr__` mutation on immutable `frozen=True` domain events instead of establishing clean declarative configuration models or coordinator interfaces upfront.
The goal of this task is to prevent this architectural anti-pattern on three levels:
1. Update [.agents/AGENTS.md](../../../../.agents/AGENTS.md) and task templates with a strict non-negotiable guardrail against runtime event mutation and `setattr` on frozen objects.
2. Require upfront interface/config specifications in Section I.3 of task documents whenever engine behaviors are overridden or suppressed.
3. Introduce an automated AST compliance check in `tests/compliance/code/test_python_ast_rules.py` prohibiting `object.__setattr__` and direct `__setattr__` invocations in `src/`.

### 2. Functional & Technical Acceptance Criteria
- [ ] `.agents/AGENTS.md` contains an explicit directive prohibiting runtime event mutation, monkey-patching, and `object.__setattr__` on domain objects/events.
- [ ] `docs/engineering/tasks/task_template.md` includes explicit guidance under Section I.3 to declare behavior override mechanisms (e.g. configuration flags or coordinator methods) during task design freeze.
- [ ] A new compliance test in `tests/compliance/code/test_python_ast_rules.py` (e.g. `test_no_object_setattr_in_production_code`) fails if any Python module under `src/` calls `object.__setattr__` or uses `setattr` to bypass `frozen=True` dataclasses.
- [ ] Existing codebase under `src/` complies with the rule (zero violations).
- [ ] Full QA gate (`run_qa.py`) passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files:**
  - `.agents/AGENTS.md`
  - `docs/engineering/tasks/task_template.md`
  - `tests/compliance/code/test_python_ast_rules.py`
  - `docs/engineering/guidelines/code/python_coding_guideline.md`
- **Work Packages:**
  - **WP1: Update Constitution & Guidelines**
    - Add rule to `.agents/AGENTS.md` under Section 6 (Code Style & Quality / Defensive Programming & Object Contracts).
    - Add corresponding guideline rule in `python_coding_guideline.md` (e.g. `CDE-PYT-020: Prohibit Runtime Mutation of Frozen Domain Objects`).
    - Update `task_template.md` Section I.3 guidance.
  - **WP2: Implement Automated AST Compliance Check**
    - Add AST visitor rule in `test_python_ast_rules.py` detecting `object.__setattr__` and `__setattr__` calls in `src/`.
  - **WP3: Quality Gate & Verification**
    - Run targeted tests and full QA suite (`run_qa.py`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Constitution & Guidelines**
  - [MODIFY] `.agents/AGENTS.md`
  - [MODIFY] `docs/engineering/tasks/task_template.md`
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md`

#### Test Code Changes
- [ ] **Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_python_ast_rules.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_python_ast_rules.py`
- [ ] **Full Static & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Module size limits enforced ($\le 400$ LOC).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-173-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
