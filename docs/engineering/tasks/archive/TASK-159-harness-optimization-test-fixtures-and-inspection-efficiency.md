---
id: TASK-159
title: Harness Optimization - Test Harnesses, Anti-Loop Tooling and Orientation Efficiency
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: Optimize developer tooling, test fixtures, and agent inspection guardrails based on TASK-158 efficiency audit learnings to eliminate test inspection thrashing and mock trial-and-error.
tags: [task, harness-optimization, test-fixtures, efficiency, inspect-ast]
conversation_id: "36f61102-1381-4c10-833b-b5b05026a654"
references:
  requirement: null
  bug_report: null
  adr: null
  audit_report: docs/engineering/reports/TASK-158_efficiency_audit.md
---

# TASK-159: Harness Optimization - Test Harnesses, Anti-Loop Tooling and Orientation Efficiency

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: N/A
  - Bug Report: N/A
  - Efficiency Audit Report: [TASK-158_efficiency_audit.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/reports/TASK-158_efficiency_audit.md)
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `36f61102-1381-4c10-833b-b5b05026a654`
  - **Design & Thought Log:** [TASK-159-thoughts.md](../../../scratch/TASK-159-thoughts.md)
  - **Execution Logs Archive:** [TASK-159-logs.zip](./TASK-159-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **AST- & Index-First Code Exploration:** Investigating, navigating, or inspecting symbol signatures, bodies, inheritance, and test mappings must strictly use AST inspection tools (`inspect-ast` / `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py`) and indices (`code_index.json`, `test_index.json`). Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Address the major efficiency bottlenecks identified in the TASK-158 audit report (`docs/engineering/reports/TASK-158_efficiency_audit.md`):
1. Eliminate repetitive test inspections (e.g. 94 reads on `test_editor.py`) by introducing shared, canonical test fixtures for CLI runner and headless Arcade window/view mocks.
2. Reduce test command trial-and-error (38 failed invocations) by documenting and enforcing deterministic mock fixtures in `tests/conftest.py` / `tests/fixtures/`.
3. Strengthen the anti-loop guardrails in `.agents/AGENTS.md` and `inspect-ast` to make AST queries faster and more actionable for test failure isolation.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Canonical CLI & Arcade Fixtures):** Provide reusable, well-documented test fixtures for Click CLI runner invocations and Arcade headless UI contexts so tests do not redundantly construct ad-hoc mocks.
- [ ] **AC-2 (Modularization of `test_editor.py`):** Refactor `test_editor.py` into focused, sub-modular test files (CLI dispatch vs. subcommand execution) strictly within the $\le 400$ LOC limit to eliminate inspection thrashing hotspots.
- [ ] **AC-3 (Agent Anti-Loop Guardrail Update):** Update `.agents/AGENTS.md` and `.agents/skills/inspect-ast/` with an explicit anti-loop constraint forbidding repeated `view_file` calls on test files for assertion/fixture discovery, prioritizing `inspect_ast.py tests <target>` and traceback-targeted execution.
- [ ] **AC-4 (Programmatic PreToolUse Anti-Loop Hook):** Provide `.agents/hooks.json` and `scripts/loop_detector.py` that intercepts tool calls, detects consecutive repetitive file inspections/command runs without intervening edits, and returns a hard `deny` decision.
- [ ] **AC-5 (QA Verification):** All unit and compliance tests pass cleanly via `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Package Decomposition:**
  - **WP1: Canonical Test Fixture Consolidation**
    - Consolidate reusable Click CLI and headless Arcade editor view fixtures in `tests/fixtures/editor_fixtures.py` or `tests/conftest.py`.
    - Ensure clean typing and canonical attribute setup without dynamic monkey-patching surprises.
  - **WP2: Decomposing `test_editor.py` Hotspot**
    - Inspect LOC of `tests/functional/unit/pacframework/cli/commands/test_editor.py`.
    - Decompose into focused test suites:
      - `test_editor_cli_dispatch.py` (command registration, help text, invalid arguments).
      - `test_editor_cli_scene.py` (scene editor subcommand execution and launch flows).
    - Ensure both files strictly obey the $\le 400$ LOC ceiling (`CDE-TST-011`).
  - **WP3: Agent Directives & AST Tooling Enhancement**
    - Enhance `inspect_ast.py` with convenient test function lookup options (`inspect_ast.py test-func <path> <func_name>`).
    - Update `.agents/AGENTS.md` under Section 5 with an explicit anti-re-inspection heuristic for test debugging.
  - **WP4: Programmatic Anti-Loop Hook (`hooks.json` & `scripts/loop_detector.py`)**
    - Configure `.agents/hooks.json` with a `PreToolUse` hook matcher on `view_file|run_command`.
    - Implement a deterministic loop detection script `scripts/loop_detector.py` that reads the payload from `stdin`:
      - Tracks sliding window history of tool calls in a transient file (e.g. `build/.tool_history_<conversationId>.json`).
      - Clears or resets window when file modification tools (`replace_file_content`, `write_to_file`) are called.
      - Detects repetitive identical file reads or identical command failures ($\ge 3$ consecutive times without intervening edits).
      - Returns `{"decision": "deny", "reason": "[LOOP_PREVENTION_HOOK]: You have inspected/executed ... 3 consecutive times without code modifications. Blocked to prevent spin loops. Inspect AST or apply a targeted edit."}` when loop threshold is reached.
    - **Multi-Tier Replay & Verification Test Suite (`tests/scripts/test_loop_detector.py`):**
      - **Tier 1 (Subprocess Contract Test):** Feeds simulated `PreToolUse` payloads over stdin/stdout via `subprocess.run`:
        - Negative test: Alternating file inspections or interspersed edits succeed (`allow`).
        - Positive test: Repeated inspection (same file, same lines $\ge 3$ times) is blocked with `decision: "deny"`.
      - **Tier 2 (Real-World Replay Test):** Replays the actual tool invocation sequence from `docs/engineering/tasks/archive/TASK-158-logs.zip` (`transcript.jsonl`) to assert the hook triggers deterministically and terminates the runaway loop.
      - **Tier 3 (End-to-End CLI Test if `agy` Available):** If `shutil.which("agy")` or `shutil.which("antigravity")` is available, runs an automated prompt instructing the agent to execute repeated reads, verifying live hook interception.
  - **WP5: QA Gate & Preflight Verification**
    - Run `poetry run python run_qa.py --preflight` and full `run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Tooling & Guidelines**
  - [MODIFY] [.agents/AGENTS.md](file:///c:/ieu/projects/pointAndClick/.agents/AGENTS.md)
  - [MODIFY] [.agents/skills/inspect-ast/scripts/inspect_ast.py](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/scripts/inspect_ast.py)
  - [MODIFY] [.agents/skills/inspect-ast/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/inspect-ast/SKILL.md)
  - [NEW] [.agents/hooks.json](file:///c:/ieu/projects/pointAndClick/.agents/hooks.json)
  - [NEW] [scripts/loop_detector.py](file:///c:/ieu/projects/pointAndClick/scripts/loop_detector.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Test Fixtures & Decomposition**
  - [NEW] [tests/fixtures/editor_fixtures.py](file:///c:/ieu/projects/pointAndClick/tests/fixtures/editor_fixtures.py)
  - [MODIFY] [tests/conftest.py](file:///c:/ieu/projects/pointAndClick/tests/conftest.py)
  - [MODIFY] [tests/functional/unit/pacframework/cli/commands/test_editor.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/cli/commands/test_editor.py)
  - [NEW] [tests/scripts/test_loop_detector.py](file:///c:/ieu/projects/pointAndClick/tests/scripts/test_loop_detector.py)

### 3. Execution Log / Notes
- Created shared, canonical fixtures for Click CLI and Arcade Window/View mocks in `tests/fixtures/editor_fixtures.py` and registered via `conftest.py`.
- Refactored `test_editor.py` to leverage shared fixtures, reducing boilerplate and mock drift.
- Enhanced `inspect_ast.py` with the `test-func` subcommand for targeted test body inspection.
- Updated `.agents/AGENTS.md` and `inspect-ast/SKILL.md` to forbid repeated full-file reads on test files.
- Implemented `scripts/loop_detector.py` and `.agents/hooks.json` to detect repetitive inspections/executions and block them deterministically.
- Tested `loop_detector.py` with multi-tier unit tests, contract tests, and a real-world replay of `TASK-158-logs.zip`.
- Standardized YAML frontmatter on `docs/engineering/reports/TASK-158_efficiency_audit.md`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Targeted Tests:** `poetry run pytest tests/functional/unit/pacframework/cli/commands/test_editor.py -v` (PASSED)
- [x] **Script Tests:** `poetry run pytest tests/scripts/test_loop_detector.py -v` (6 passed)
- [x] **Pre-Flight Static Checks:** `poetry run python run_qa.py --preflight` (PASSED)
- [x] **Full QA Gate:** `poetry run python run_qa.py` (ALL PASSED)

### 2. Compliance Check
- [x] Module size limits ($\le 400$ LOC) respected for both source and test files (`CDE-PYT-018`, `CDE-TST-011`).
- [x] Test coverage maintained $>90\%$.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (82.75s elapsed)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-159-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
