---
id: TASK-209
title: integrate-module-map-and-refactoring-impact-into-inspect-ast
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-209: Integrate module map queries, package hierarchies, and refactoring impact discovery into inspect-ast."
tags: [task, harness_optimization, inspect_ast, module_map, ast, tooling]
---

# TASK-209: Integrate Module Map and Refactoring Impact into Inspect-AST

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Requirement: None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, agents frequently bypass `docs/product/architecture/module_map.md` and read source files with `view_file` because module architecture is in a separate markdown file while symbol queries are in `inspect_ast.py`. Furthermore, model and symbol refactorings suffer from iterative test-failure loops because discovering all impacted test fixtures and call sites requires manual grep/test runs. This task integrates module map hierarchies (`map`, `packages`, `modules`) and refactoring impact discovery (`impact`, `refs`) directly into `.agents/skills/inspect-ast/scripts/inspect_ast.py`.

### 2. Functional & Technical Acceptance Criteria
- [ ] `inspect_ast.py` supports commands for architectural overview:
  - `inspect_ast.py map [package]`: Displays packages, subpackages, and single-responsibility descriptions parsed from `module_map.md` or AST docstrings.
  - `inspect_ast.py modules <package>`: Lists all modules in a given package with summary docstrings and line counts.
- [ ] `inspect_ast.py` supports refactoring impact discovery:
  - `inspect_ast.py impact <symbol_or_attribute>`: Performs an AST search across `src/` and `tests/` finding all class instantiations, attribute accesses, kwargs, and test fixtures referencing the symbol, enabling single-turn refactoring scoping.
- [ ] All new subcommands are covered by unit tests in `tests/functional/unit/skills/test_inspect_ast.py`.
- [ ] Preflight static checks (`poetry run python run_qa.py --preflight`) pass with zero errors.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **CLI Commands to add in `inspect_ast.py`:**
  - `map`: Parse `module_map.md` (or index metadata) to show high-level architectural layers and packages.
  - `modules`: List modules under a target package path with their class/function counts and line counts.
  - `impact`: Scan ASTs in `src/` and `tests/` for identifiers, attribute lookups, or keyword arguments matching a target name.
- **Target Files & Work Packages:**
  - **WP1: Inspect-AST CLI Extensions & Logic**
    - Source: `.agents/skills/inspect-ast/scripts/inspect_ast.py`
    - Tests: `tests/functional/unit/skills/test_inspect_ast.py`
    - Documentation: `.agents/skills/inspect-ast/SKILL.md`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Full Quality Gate & Skills Synchronisation**
    - Verification: `poetry run python run_qa.py` -> commit
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `.agents/skills/inspect-ast/scripts/inspect_ast.py` | Script | 320 | +70 | Decompose sub-parsers / helpers if >400 LOC |
  | `tests/functional/unit/skills/test_inspect_ast.py` | Test | 180 | +60 | Keep (<250 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
*(To be populated during implementation)*

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Unit Tests: `poetry run pytest tests/functional/unit/skills/test_inspect_ast.py`
- [ ] Static Code Analysis: `poetry run python run_qa.py --preflight`

### 2. Compliance Check
- [ ] Module size limits $\le 400$ LOC respected.
- [ ] Keyword-only parameters used.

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
- [ ] Zip the conversation log folder to `TASK-209-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
