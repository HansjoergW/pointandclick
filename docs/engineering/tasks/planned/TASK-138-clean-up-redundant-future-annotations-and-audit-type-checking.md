---
id: TASK-138
title: Clean Up Redundant Future Annotations and Audit Type Checking Guards
type: task
status: planned
task_type: REFACTORING
description: Audit and eliminate redundant `from __future__ import annotations` across modules where runtime evaluation is not needed, and streamline `if TYPE_CHECKING` guards to only legitimate circular dependency prevention.
tags: [task, refactoring, type-checking, future-annotations, imports, code-hygiene]
conversation_id: "74a92c96-8973-42d3-a9aa-5da1f95b3fc0"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-138: Clean Up Redundant Future Annotations and Audit Type Checking Guards

## metadata
- **Status:** PLANNED
- **Task Type:** REFACTORING
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `74a92c96-8973-42d3-a9aa-5da1f95b3fc0`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-138-logs.zip](./TASK-138-logs.zip)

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
Across `src/pacframework/`, numerous modules include `from __future__ import annotations` and `if TYPE_CHECKING:` guards by default, even in self-contained algorithmic or utility modules where neither circular imports nor postponed annotation evaluation is required in Python 3.12+.
The goal of this task is to systematically audit all occurrences of `from __future__ import annotations` and `if TYPE_CHECKING:` across `src/`, retain them strictly where legitimate cycle avoidance or forward references mandate them (e.g. `GameContext`), and remove redundant boilerplate imports across clean leaf/core modules.

### 2. Functional & Technical Acceptance Criteria
- [ ] Systematically audit the 26+ files currently importing `from __future__ import annotations` in `src/`.
- [ ] Remove `from __future__ import annotations` in modules that do not utilize `if TYPE_CHECKING:` or unresolved forward type references.
- [ ] Audit `if TYPE_CHECKING:` blocks: convert imports to standard top-level imports wherever no actual runtime circular dependency exists.
- [ ] Ensure that for legitimate `if TYPE_CHECKING:` guards (e.g., in `GameContext` or coordinators), `from __future__ import annotations` is correctly retained so runtime evaluation does not fail with `NameError`.
- [ ] All code strictly passes static analysis (`ruff check`, `ruff format`, `pyright` in standard mode) and all functional and compliance tests (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Categorization of Occurrences:**
  - **Category A (Must Keep):** Modules using `if TYPE_CHECKING:` for types that cannot be imported at runtime without cycles (e.g. `src/pacframework/core/context.py`). `from __future__ import annotations` must stay.
  - **Category B (Redundant Annotations):** Modules with no `if TYPE_CHECKING:` and standard Python 3.12 union syntax (`X | None`) (e.g. `src/pacframework/core/events/bus.py`, `src/pacframework/core/navigation/astar.py`, `src/pacframework/core/navigation/visibility_graph.py`). `from __future__ import annotations` can be safely removed.
  - **Category C (Unnecessary TYPE_CHECKING):** Modules using `if TYPE_CHECKING:` purely out of habit, where top-level static imports cause no cyclic dependencies. Convert to standard imports and evaluate if `from __future__ import annotations` can be dropped.
- **Target Files & Symbol Contracts (from `code_index.json` & `test_index.json`):**
  - **WP1: Core Subsystems Audit & Cleanup**
    - Source: `src/pacframework/core/events/`, `src/pacframework/core/navigation/`, `src/pacframework/core/registries/`
    - Tests: `tests/functional/unit/pacframework/core/`
  - **WP2: Presentation & Command Layer Audit & Cleanup**
    - Source: `src/pacframework/presentation/commands/`, `src/pacframework/presentation/coordinators/`, `src/pacframework/presentation/ui/`
    - Tests: `tests/functional/unit/pacframework/presentation/`
  - **WP3: Full Verification & QA Gate**
    - Verification: `poetry run python run_qa.py` (formatting, linting, typing, test suite)

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Core Layer Imports**
  - [MODIFY] `src/pacframework/core/events/bus.py`
  - [MODIFY] `src/pacframework/core/navigation/astar.py`
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py`
  - [MODIFY] `src/pacframework/core/navigation/protocols.py`
  - [MODIFY] `src/pacframework/core/navigation/visibility_graph.py`
  - [MODIFY] `src/pacframework/core/registries/key_mapping.py`
- [ ] **Component: Presentation & Command Layer Imports**
  - [MODIFY] `src/pacframework/presentation/commands/...`
  - [MODIFY] `src/pacframework/presentation/coordinators/...`
  - [MODIFY] `src/pacframework/presentation/ui/...`

#### Test Code Changes (New & Modified Tests)
- [ ] **Compliance & Regression Verification**
  - Verification: `poetry run python run_qa.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Pyright Static Type Checking:** `poetry run pyright`
- [ ] **Ruff Linter & Formatter:** `poetry run ruff check .` and `poetry run ruff format --check .`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] No broken runtime imports or `NameError` due to missing annotations on delayed types.
- [ ] Clean architecture and static import integrity maintained.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-138-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
