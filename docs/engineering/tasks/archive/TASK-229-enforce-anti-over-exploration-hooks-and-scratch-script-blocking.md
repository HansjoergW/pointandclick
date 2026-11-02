---
id: TASK-229
title: enforce-anti-over-exploration-hooks-and-scratch-script-blocking
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-229: Implement hard environmental constraints to prevent agent over-exploration, enforce action budgets (advisory at 7, deny at 10), block auxiliary scratch script execution, and update hook registrations."
tags: [task, harness_optimization, exploration_guardrails, loop_detector, environment_hooks]
---

# TASK-229: Enforce Anti-Over-Exploration Hooks and Scratch Script Blocking

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `acf3820c-2257-450f-9300-97e375199abd`
  - **Review Conversation ID:** `acf3820c-2257-450f-9300-97e375199abd`
  - **Implementation Conversation ID:** `acf3820c-2257-450f-9300-97e375199abd`
  - **Retrospective Conversation ID:** `acf3820c-2257-450f-9300-97e375199abd`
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
  3. **Targeted View Only:** Exploratory full-file reads (`view_file` / `read_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. Reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content` / `edit_file`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Agents frequently succumb to a verification reflex when diagnosing known bugs, writing ad-hoc scratch reproduction scripts and executing unbounded exploratory inspections instead of directly editing target code and validating with existing unit tests. This task implements hard environmental enforcement mechanisms in developer tooling and environment hooks:
1. Intercepting and blocking the execution of auxiliary scratch scripts (`scratch/`, `.gemini/.../scratch/`, root scratch files).
2. Enforcing a calibrated consecutive exploration action budget (non-blocking advisory at 7 non-edit calls, hard gate intervention at 10 non-edit calls).
3. Updating hook registrations in `.agents/hooks.json` to monitor modern tool names (`read_file`, `write_file`, `edit_file`, `run_command`).
4. Synchronizing developer workflow guidelines in `.agents/AGENTS.md` and `docs/engineering/guidelines/dev/`.

### 2. Functional & Technical Acceptance Criteria
- [x] **Scratch Execution Block:** The environment hook (`scripts/loop_detector.py`) intercepts `run_command` payloads attempting to run ad-hoc scratch python scripts (matching paths like `scratch/`, `.gemini/**/scratch/`, `scratch_*.py`, `repro_*.py`, `tmp_*.py`), rejecting execution with clear diagnostic guidance to run targeted pytest suites instead (`poetry run pytest tests/...`). Legitimate project scripts (`scripts/*.py`, `demo_game/...`, `.agents/...`) must remain permitted.
- [x] **Consecutive Exploration Budget Gate:**
  - The hook tracks consecutive read/inspection and command operations without code modifications.
  - **Advisory Level (7 calls):** Generates a non-blocking advisory encouraging the agent to pivot to direct edits or targeted testing.
  - **Intervention Gate (10 calls):** Rejects further inspection calls with a hard deny until a code/test mutation (`edit_file`, `replace_file_content`, `write_file`) is performed or user feedback is requested.
  - **Reset Mechanism:** Any file edit or creation on project source/tests immediately resets the exploration counter to 0.
- [x] **Hook Registration Modernization:** Update `.agents/hooks.json` matcher to include `read_file`, `edit_file`, `write_file` alongside existing legacy tools (`view_file`, `run_command`, `replace_file_content`, `write_to_file`).
- [x] **Constitution & Guidelines Synchronization:** `.agents/AGENTS.md` and developer guidelines (`docs/engineering/guidelines/dev/`) reflect the updated 7/10 exploration budget rules and the prohibition of scratch scripts.
- [x] **Automated Compliance & Unit Tests:** Unit tests in `tests/scripts/test_scratch_guard.py` verify that scratch scripts are rejected, legitimate scripts are allowed, consecutive operations trigger advisory at 7 and deny at 10, and file edits reset the state.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Hook Architecture & Tool Interception:**
  - Modernize `EDIT_TOOL_NAMES` in `scripts/loop_detector.py` to include `edit_file`, `write_file`, `replace_file_content`, `multi_replace_file_content`, `write_to_file`.
  - Add scratch script detection helper: `_is_scratch_script_command(cmd: str) -> bool`.
  - Update `evaluate_tool_call` to evaluate scratch command checks before recording history.
  - Track consecutive non-edit calls across all monitored read/command operations in history state.
  - Issue `advisory` when consecutive non-edit operations reach 7; issue `deny` when reaching 10.
- **Target Files & Work Packages:**
  - **WP1: Scratch Execution Interceptor, Exploration Budget & Hook Config**
    - Source: `scripts/loop_detector.py`, `.agents/hooks.json`
    - Tests: `tests/scripts/test_scratch_guard.py` (new), `tests/scripts/test_loop_detector.py` (update/verify)
    - Gate: `poetry run pytest tests/scripts/` + `poetry run python run_qa.py --preflight`
  - **WP2: Guideline & Constitution Synchronization**
    - Source: `.agents/AGENTS.md`, `docs/engineering/guidelines/dev/`
    - Documentation update with rule alignment.
    - Gate: Preflight check
  - **WP3: Full QA Gate & Verification**
    - Monolithic verification: `poetry run python run_qa.py`

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `scripts/loop_detector.py` | Tool | 304 | +45 | Monitor LOC strictly ($\le 360$ LOC, well under 400 ceiling) |
  | `.agents/hooks.json` | Config | 17 | +2 | Keep (<50 LOC) |
  | `tests/scripts/test_loop_detector.py` | Test | 197 | 0 | Keep unchanged (<200 LOC) |
  | `tests/scripts/test_scratch_guard.py` | Test | 0 (New) | ~110 | New dedicated test module (<200 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Environment Hooks**
  - [MODIFY] `scripts/loop_detector.py`
  - [MODIFY] `.agents/hooks.json`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/scripts/test_scratch_guard.py`
  - [VERIFY] `tests/scripts/test_loop_detector.py`

#### Documentation & Guidelines
- [x] **Constitution & Guidelines**
  - [MODIFY] `.agents/AGENTS.md`

### 3. Execution Log / Notes
Implemented calibrated exploration budget guardrails (advisory at 7 consecutive operations, hard deny at 10 consecutive operations) and scratch script execution blocking in scripts/loop_detector.py.
Updated .agents/hooks.json matcher to include 
ead_file, edit_file, and write_file.
Synchronized prompt constitution in .agents/AGENTS.md.
Created comprehensive unit tests in 	ests/scripts/test_scratch_guard.py verifying detection, blocking, threshold advisories, and state resets.
Verified all unit tests and passed full monolithic QA check cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Targeted Unit Tests:** `poetry run pytest tests/scripts/test_scratch_guard.py tests/scripts/test_loop_detector.py`
- [x] **Static Preflight:** `poetry run python run_qa.py --preflight`
- [x] **Full QA Verification:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Module size limits ($\le 400$ LOC) maintained across all modified/new files.

### 3. Test & Verification Output
`	ext
========================================================================
  Point & Click Adventure -- FULL QA CHECK
========================================================================
  SUMMARY (131.76s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest E2E (Scene Designer)
  [PASS]  Pytest Tools
  [PASS]  Pytest Repository Scripts
  [PASS]  Pytest Agent Skills
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game)
  [PASS]  Pytest Compliance (Demo Game)
========================================================================
  All checks passed!
========================================================================
`

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 9 user turns / 138 agent steps
- **Phases (Tools & Turns):** Prep: 26 tools (5 user turns) | Impl: 96 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 23 calls (before first code edit) | Prep Orient: 26 calls
- **Total Tool Invocations:** 122
- **Top Tools:** `run_command`: 67 (54.9%), `read_file`: 31 (25.4%), `edit_file`: 17 (13.9%), `write_file`: 4 (3.3%), `manage_task`: 2 (1.6%)
- **Code Churn:** +489 / -253 lines (Net: +236, Total: 742 across 7 files)
- **Read-to-Write Ratio:** 2.30 | **AST-to-View Ratio:** 0.10 | **Targeted Inspection Ratio:** 0.10

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `loop_detector.py` (14 views): `c:/ieu/projects/pointAndClick/scripts/loop_detector.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (14x on 'loop_detector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (23 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (7 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (5 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (31 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Phase-Aware Guardrails:** Exploration budgets must be conditioned on having an active implementation task so that exploratory phases (scoping, requirements, task definition, and spec drafting) are never blocked.
- **Categorical Exemption of Safe Inspection Tools:** Non-destructive analysis commands (inspect_ast.py, check_spec_drift.py, git status/diff, doc reading) must be exempted from consecutive non-edit limits so that genuine research does not trigger false positive denials.
- **Hook JSON Proto Schema Compliance:** PreToolUse hook responses must only use schema-supported fields (decision,


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-229-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.


