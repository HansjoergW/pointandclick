---
id: TASK-127
title: Modularize Pathfinding Subsystem and Decompose Navigation Graph
type: task
status: planned
task_type: REFACTORING
description: Decompose pathfinding.py into cohesive modules (A* search, visibility graph builder, clearance expansion) and reduce pathfinding module size strictly below 400 lines.
tags: [task, refactoring, pathfinding, navigation, a-star, visibility-graph, clearance]
conversation_id: "72dd5aa0-b4b2-4d60-a3b5-8cc0ec213470"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/python_coding_guideline.md
---

# TASK-127: Modularize Pathfinding Subsystem and Decompose Navigation Graph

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
  - **Execution Logs Archive:** [TASK-127-logs.zip](./TASK-127-logs.zip) (Created during archiving)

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
Decompose `src/pacframework/core/navigation/pathfinding.py` (457 lines) into cohesive, granular modules separated by distinct algorithmic responsibilities (Visibility Graph construction, A* search routing, and Clearance expansion). Remove `pathfinding.py` from the compliance whitelist.

### 2. Functional & Technical Acceptance Criteria
- [ ] `pathfinding.py` and all extracted navigation modules strictly adhere to `<= 400` lines of code.
- [ ] The algorithmic separation provides balanced domain granularity:
  - Graph construction and visibility checks are separated from search algorithm execution.
  - Clearance calculation / polygon inset expansion logic is encapsulated.
- [ ] Existing pathfinding behavior, obstacle evasion, and non-convex walkbox handling remain 100% intact with bitwise identical or equivalent path routes.
- [ ] Whitelist entry for `src/pacframework/core/navigation/pathfinding.py` is removed from `tests/compliance/code/test_module_size.py`.
- [ ] Full test coverage and QA suite passes (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Decomposition:**
  - `pacframework/core/navigation/visibility_graph.py`: Node generation, line-of-sight ray checks, and visibility edge construction.
  - `pacframework/core/navigation/astar.py`: Generic or domain-specific A* search algorithm implementation (open/closed set, heuristic evaluation, path reconstruction).
  - `pacframework/core/navigation/pathfinding.py`: High-level `Pathfinder` coordinator orchestrating clearance expansion, graph querying, and route smoothing.
- **Target Files & Work Packages:**
  - WP1: Extract `astar.py` and graph structures.
  - WP2: Extract `visibility_graph.py` ray/edge checks.
  - WP3: Refactor `pathfinding.py` as clean orchestrator.
  - WP4: Update test suite and compliance whitelist.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Navigation Subsystem**
  - [NEW] `src/pacframework/core/navigation/astar.py`
  - [NEW] `src/pacframework/core/navigation/visibility_graph.py`
  - [MODIFY] `src/pacframework/core/navigation/pathfinding.py`

#### Test Code Changes
- [ ] **Unit & Compliance Tests**
  - [MODIFY] `tests/compliance/code/test_module_size.py`

### 3. Execution Log / Notes
*(To be filled during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/core/navigation/`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Target module <= 400 lines.
- [ ] Whitelist entry removed.

### 3. Test & Verification Output
*(To be populated after execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-127-logs.zip`.
- [ ] Update metadata and archive task file.
