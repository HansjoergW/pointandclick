---
id: TASK-237
title: modernize-module-size-policy-and-guidelines
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-237: Modernize module size limit rules (CDE-PYT-018, CDE-TST-011) from rigid 400 LOC ceilings to flexible, tiered thresholds enabled by AST inspector navigation."
tags: [task, harness_optimization, guidelines, compliance, ast]
---

# TASK-237: Modernize Module Size Policy and Guidelines

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
  - Python Coding Guideline: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Test Structure Guideline: [docs/engineering/guidelines/code/test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
  - Constitution / Agent Rules: [.agents/AGENTS.md](../../../.agents/AGENTS.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `f7907f0a-55e0-43cd-b068-c5094c93b14d`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-237-logs.zip](./TASK-237-logs.zip)
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Modernize the module size limit rules (`CDE-PYT-018` for source files and `CDE-TST-011` for test files) from rigid 400-line ceilings to flexible, tiered thresholds. Since agents now inspect code semantically via `ast-inspector` without dumping entire files into the prompt context, the original token-protection bottleneck is gone. The new policy avoids artificial micro-fragmentation while still protecting against unwieldy 1000+ line God objects.

### 2. Functional & Technical Acceptance Criteria
- [ ] Tiered size thresholds defined for production source code (`src/`):
  - Normal/Green Zone: $\le 500$ LOC (standard cohesive module).
  - Soft Advisory Zone: $500$–$800$ LOC (allowed for cohesive classes/views like `main_window.py` or complex state coordinators).
  - Hard Ceiling: $> 800$ LOC (strict failure requiring architectural decomposition).
- [ ] Tiered size thresholds defined for test code (`tests/`):
  - Normal/Green Zone: $\le 500$ LOC.
  - Soft Advisory Zone: $500$–$800$ LOC.
  - Hard Ceiling: $> 800$ LOC.
- [ ] Updated engineering guidelines:
  - `docs/engineering/guidelines/code/python_coding_guideline.md` (`CDE-PYT-018`).
  - `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-011`).
- [ ] Updated constitution directives in `.agents/AGENTS.md` to reflect the modernized guidelines.
- [ ] Updated compliance checks and test assertions:
  - `tests/compliance/code/test_module_size.py`
  - `tests/compliance/code/test_test_module_size.py`
  - Any pre-flight checks or task creation templates enforcing $\le 400$ LOC.
- [ ] Full QA suite passes (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Policy Evolution:**
  - Transition from binary pass/fail at 400 LOC to a tiered model (Normal $\le 500$, Advisory $500$–$800$, Hard Failure $> 800$).
  - Clarify when modules in the 500–800 range are legitimate (single cohesive class, UI window shell, complex reducer) vs when they breach Single Responsibility Principle.
- **Target Files & Work Packages:**
  - **WP1: Guidelines and Constitution Alignment**
    - Target: `docs/engineering/guidelines/code/python_coding_guideline.md` (`CDE-PYT-018`)
    - Target: `docs/engineering/guidelines/code/test_structure_guideline.md` (`CDE-TST-011`)
    - Target: `.agents/AGENTS.md` (Module size directives)
    - Target: `docs/engineering/tasks/task_template.md`
  - **WP2: Compliance Tests Refactoring**
    - Target: `tests/compliance/code/test_module_size.py`
    - Target: `tests/compliance/code/test_test_module_size.py`
    - Verify: `poetry run pytest tests/compliance/code/test_module_size.py tests/compliance/code/test_test_module_size.py`
  - **WP3: Full Quality Gate Verification**
    - Target: Run full `poetry run python run_qa.py`.

---

## II. HOW (Real-Time Implementation Log)

### Work Packages Execution
*(To be filled during task implementation)*

---

## III. QA (Quality Assurance Gate)

- [ ] `poetry run ruff check .`
- [ ] `poetry run ruff format --check .`
- [ ] `poetry run pyright`
- [ ] `poetry run python run_qa.py`

