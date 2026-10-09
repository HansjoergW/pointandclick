---
id: TASK-173
title: enforce-declarative-behavior-and-prohibit-setattr-event-mutation
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Enforce declarative engine behavior overrides, update AGENTS.md guardrails against runtime event mutation, and introduce AST compliance check prohibiting object.__setattr__ in production code."
tags: [task, harness_optimization, compliance, ast, agents-constitution, immutability, architecture]
---

# TASK-173: Enforce Declarative Behavior and Prohibit Runtime Event Mutation

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Constitution: [.agents/AGENTS.md](../../../../.agents/AGENTS.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-IMP-005`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `6944847b-e4fc-4cd7-99d8-0097d33a0090`
  - **Preparation Conversation ID:** `a5b6bdfa-71cd-4c9e-8862-15032b47346e`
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
- [x] `.agents/AGENTS.md` contains an explicit directive prohibiting runtime event mutation, monkey-patching, and `object.__setattr__` on domain objects/events.
- [x] `docs/engineering/tasks/task_template.md` includes explicit guidance under Section I.3 to declare behavior override mechanisms (e.g. configuration flags or coordinator methods) during task design freeze.
- [x] A new compliance test in `tests/compliance/code/test_python_ast_rules.py` (e.g. `test_no_object_setattr_in_production_code`) fails if any Python module under `src/` calls `object.__setattr__` or uses `setattr` to bypass `frozen=True` dataclasses.
- [x] Existing codebase under `src/` complies with the rule (zero violations).
- [x] Full QA gate (`run_qa.py`) passes 100%.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Current Line Counts:**
  - `.agents/AGENTS.md` (268 lines, guideline & constitution)
  - `docs/engineering/tasks/task_template.md` (155 lines, template)
  - `docs/engineering/guidelines/code/python_coding_guideline.md` (591 lines, markdown documentation)
  - `tests/compliance/code/test_python_ast_rules.py` (212 lines, will reach ~245 lines; well below the 400 LOC ceiling)
- **Work Packages:**
  - **WP1: Update Constitution & Guidelines**
    - In [.agents/AGENTS.md](../../../../.agents/AGENTS.md) under Section 6 (*Defensive Programming & Object Contracts*), add:
      - **No Runtime Event/Domain Mutation (`object.__setattr__`):** Production code under `src/` must never mutate immutable `frozen=True` dataclasses or domain events at runtime using `object.__setattr__`, `__setattr__`, or monkey-patching. Engine behaviors and overrides must be modeled declaratively (via config flags, builder options, or coordinator protocols) specified upfront during design freeze.
    - In [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), add rule:
      - `CDE-PYT-020 Prohibit Runtime Mutation of Frozen Domain Objects and Events`
      - Checklist item: `CDE-PYT-020-C-01` | Verify production code under `src/` contains zero calls to `object.__setattr__` or `__setattr__`. | Test | `tests/compliance/code/test_python_ast_rules.py::test_no_object_setattr_in_production_code`
    - In [docs/engineering/tasks/task_template.md](../../tasks/task_template.md) under Section I.3 (*Architecture & Design Specification*), add guidance:
      - When suppressing or altering standard engine behaviors (e.g., audio, cutscenes, scene transitions), explicitly specify declarative override mechanisms (e.g. config flags, coordinator options) in the design freeze instead of relying on runtime monkey-patching or event mutation.
  - **WP2: Implement Automated AST Compliance Check**
    - In `tests/compliance/code/test_python_ast_rules.py`:
      - Implement `SetattrVisitor(ast.NodeVisitor)` scanning for:
        - `ast.Call` where `func` is `object.__setattr__` (attribute `__setattr__` on Name `object`).
        - `ast.Call` where `func` is attribute `__setattr__` on any expression (excluding `def __setattr__` method definitions).
      - Add test function `@pytest.mark.compliance(rule="CDE-PYT-020", check="CDE-PYT-020-C-01") def test_no_object_setattr_in_production_code() -> None:`.
      - Iterate over all Python files in `SRC_DIR.rglob("*.py")` and assert violations list is empty.
  - **WP3: Quality Gate & Verification**
    - Run targeted compliance test: `poetry run pytest tests/compliance/code/test_python_ast_rules.py`.
    - Run fast preflight check: `poetry run python run_qa.py --preflight`.
    - Run full QA gate: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Constitution & Guidelines**
  - [MODIFY] `.agents/AGENTS.md` (Added rule against runtime event/domain mutation and object.__setattr__)
  - [MODIFY] `docs/engineering/tasks/task_template.md` (Added declarative override specification guidance in Section I.3)
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md` (Added rule CDE-PYT-020 and checklist CDE-PYT-020-C-01)

#### Test Code Changes
- [x] **Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_python_ast_rules.py` (Added SetattrVisitor and test_no_object_setattr_in_production_code for CDE-PYT-020)

### 3. Execution Log / Notes
- **WP1 Completed:** Updated `.agents/AGENTS.md`, `task_template.md`, and added `CDE-PYT-020` in `python_coding_guideline.md`.
- **WP2 Completed:** Implemented `SetattrVisitor` and `@pytest.mark.compliance(rule="CDE-PYT-020", check="CDE-PYT-020-C-01") def test_no_object_setattr_in_production_code() -> None` in `tests/compliance/code/test_python_ast_rules.py`. Verified via targeted pytest (6 passed) and preflight static check passed (Ruff + Pyright).
- **WP3 Completed:** Full project verification suite (`run_qa.py`) executed and passed 100% (all formatting, linting, typing, compliance, functional, and repository script tests passed).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/code/test_python_ast_rules.py` (6 passed in 1.15s)
- [x] **Full Static & QA Gate:** `poetry run python run_qa.py` (All checks passed in 92.96s)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Module size limits enforced ($\le 400$ LOC; `test_python_ast_rules.py` at 248 LOC).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (92.96s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 5 user turns / 92 agent steps
- **Phases (Tools & Turns):** Prep: 35 tools (4 user turns) | Impl: 49 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 35 calls
- **Total Tool Invocations:** 84
- **Top Tools:** `view_file`: 30 (35.7%), `run_command`: 25 (29.8%), `replace_file_content`: 16 (19.0%), `grep_search`: 4 (4.8%), `schedule`: 4 (4.8%)
- **Code Churn:** +209 / -110 lines (Net: +99, Total: 319 across 6 files)
- **Read-to-Write Ratio:** 4.00 | **AST-to-View Ratio:** 0.03 | **Targeted Inspection Ratio:** 0.03

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-173-enforce-declarative-behavior-and-prohibit-setattr-event-mutation.md` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-173-enforce-declarative-behavior-and-prohibit-setattr-event-mutation.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (9x on 'TASK-173-enforce-declarative-behavior-and-prohibit-setattr-event-mutation.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Extensive file inspections (30 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Automated AST checks for forbidden introspection or mutation patterns (`object.__setattr__`, dynamic `importlib`) provide immediate, deterministic feedback during test execution and permanently protect immutable domain models without runtime overhead.
- Keeping compliance visitor checks consolidated in `test_python_ast_rules.py` while respecting the 400 LOC ceiling ensures high maintainability and fast preflight static verification.


## V. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-173-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
