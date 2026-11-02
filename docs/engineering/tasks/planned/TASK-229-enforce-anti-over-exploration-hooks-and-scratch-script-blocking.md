---
id: TASK-229
title: enforce-anti-over-exploration-hooks-and-scratch-script-blocking
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-229: Implement hard environmental constraints to prevent agent over-exploration, enforce action budgets, and block auxiliary scratch script execution."
tags: [task, harness_optimization, exploration_guardrails, loop_detector, environment_hooks]
---

# TASK-229: Enforce Anti-Over-Exploration Hooks and Scratch Script Blocking

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5ddfda9b-5f5e-4607-b3f8-164699804202`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-229-preparation-logs.zip](./TASK-229-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-229-logs.zip](./TASK-229-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-229-retro-logs.zip](./TASK-229-retro-logs.zip) (Optional)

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
Agents frequently succumb to a verification reflex when diagnosing known bugs, writing ad-hoc scratch reproduction scripts and executing unbounded exploratory inspections instead of directly editing target code and validating with existing unit tests. This task implements hard environmental enforcement mechanisms in developer tooling and environment hooks: (1) blocking the creation and execution of auxiliary scratch scripts, (2) enforcing a hard non-edit consecutive exploration budget ($\le 4$ inspection/command calls without a source edit), and (3) updating developer workflow guidelines and test runners to ensure fast targeted test cycles rather than scratch-pad debugging.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Scratch Execution Block:** The environment hooks actively intercept and reject attempts to run ad-hoc python scripts located in temporary scratch directories (e.g. `.gemini/.../scratch/*.py` or standalone root scripts) when running in active implementation mode, instructing the agent to use targeted pytest suites instead.
- [ ] **Consecutive Exploration Budget Gate:** The tool interception / loop detector hook (`scripts/loop_detector.py` or pre-command hook) tracks consecutive inspection and command operations without code edits (`edit_file` / `replace_file_content` / `write_file` on `src/` or `demo_game/`). If the count exceeds 4 calls during active task implementation, the hook blocks further exploration and requires a targeted edit or explicit user communication.
- [ ] **Fast Targeted Test Execution Standard:** The project guidelines (`AGENTS.md` and `docs/engineering/guidelines/dev/`) explicitly forbid scratch reproduction scripts and mandate running targeted test files (`poetry run pytest tests/...`) as the sole debugging and verification mechanism.
- [ ] **Automated Compliance & Unit Tests:** Unit tests verify that the hook correctly counts non-edit turns, resets on source code edits, and denies out-of-bounds scratch executions.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Hook Architecture:**
  - Enhance `scripts/loop_detector.py` (or the repository hook engine) to maintain an in-memory or ephemeral session state tracking consecutive non-mutation tool calls.
  - Intercept shell execution commands (`poetry run python <path>`) where `<path>` points to scratch paths (`scratch/`, `.gemini/`, temporary paths).
- **Target Files & Work Packages:**
  - **WP1: Scratch Execution Interceptor & Exploration Budget Counter**
    - Source: `scripts/loop_detector.py` (or dedicated hook module `tools/hooks/`)
    - Tests: `tests/functional/unit/tools/hooks/test_exploration_guard.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Guideline & Prompt Constitution Synchronization**
    - Source: `.agents/AGENTS.md`, `docs/engineering/guidelines/dev/`
    - Documentation update and alignment of rule IDs (`ENV-EXP-001`, `ENV-EXP-002`).
    - Gate: Preflight check -> `git commit`
  - **WP3: Full QA Gate & Verification**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) -> final commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `scripts/loop_detector.py` | Tool | ~140 | +50 | Keep (<200 LOC) |
  | `tests/functional/unit/tools/test_loop_detector.py` | Test | ~100 | +60 | Keep (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Environment Hooks**
  - [MODIFY] `scripts/loop_detector.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/tools/test_exploration_guard.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/tools/`
- [ ] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
*(To be populated during QA)*

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
*(Populated during archiving)*

### 2. File Inspection Hotspots & Friction Loops
*(Populated during archiving)*

### 3. Detected Recurrences & Lessons Evaluated
*(Populated during archiving)*

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-229-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

