---
id: TASK-136
title: Enforce Static Import Integrity (No Importlib Cycle Bypasses) and Prevent Raw Index Inspections
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: Forbid dynamic importlib bypasses used to circumvent circular import detection in framework code, enforce compliance via automated tests, and anchor inspect_ast find usage to prevent token-heavy view_file operations on code_index.json.
tags: [task, compliance, guidelines, importlib, token-efficiency, inspect-ast, code-index]
conversation_id: "7453693a-3be6-404c-8a62-726e2fdc84d6"
references:
  requirement: null
  bug_report: null
  adr: null
  efficiency_report: docs/engineering/reports/analyze_tasks_134_135.md
---

# TASK-136: Enforce Static Import Integrity (No Importlib Cycle Bypasses) and Prevent Raw Index Inspections

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Efficiency Report: [docs/engineering/reports/analyze_tasks_134_135.md](../../reports/analyze_tasks_134_135.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `7453693a-3be6-404c-8a62-726e2fdc84d6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-136-logs.zip](./TASK-136-logs.zip)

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
The efficiency audit of TASK-134 and TASK-135 documented in [analyze_tasks_134_135.md](../../reports/analyze_tasks_134_135.md) revealed three critical architectural and operational friction points:
1. **Dynamic Import Bypasses (`importlib.import_module`):** In TASK-135, an agent introduced a local `importlib.import_module(...)` call within a helper function in `entities.py` to bypass circular dependency checks instead of cleanly restructuring the code with protocols or static acyclic imports. Dynamic imports inside business or framework logic mask architectural coupling and must be forbidden.
2. **Raw File Inspections of `code_index.json`:** In TASK-134, agents performed 61 `view_file` calls directly on `code_index.json` (pushing the `view_file` ratio to 68.8%) instead of using the token-optimized CLI command `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>`. This wastes token budget and slows down execution.
3. **In-Flight Loops on `view_file`:** During TASK-134, the agent was caught in an execution loop reading the exact same lines of `code_index.json` repeatedly until human intervention stopped it. We need an explicit behavioral constraint in `AGENTS.md` and automated loop detection in `analyze_task_efficiency.py`.

This task creates a strict coding guideline rule and automated compliance test against dynamic `importlib` bypasses in `src/pacframework/`, refactors existing dynamic imports in `ArcadeAudioDriver`, and anchors explicit constraints in `AGENTS.md`, `inspect-ast` skill, and `analyze-task-efficiency` heuristics to prevent `view_file` on `code_index.json`.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Guideline Rule `CDE-PYT-019`):** A new rule `CDE-PYT-019` ("Static Import Integrity / No Dynamic Importlib Bypasses") is added to `docs/engineering/guidelines/code/python_coding_guideline.md` with explicit good/bad examples and a checklist.
- [x] **AC2 (Codebase Clean-Up):** Replace dynamic `importlib.import_module("arcade")` in `src/pacframework/core/audio/driver.py` with static `import arcade`.
- [x] **AC3 (Automated Compliance Test for `CDE-PYT-019`):** A compliance test `test_no_dynamic_importlib_in_production_code` in `tests/compliance/code/test_python_ast_rules.py` uses AST analysis (`ast.Import`, `ast.ImportFrom`, and `ast.Call` for `__import__` / `importlib.import_module`) to assert that production source files under `src/pacframework/` do not import or invoke dynamic module loaders.
- [x] **AC4 (Agent Directive in `AGENTS.md`):** Update `.agents/AGENTS.md` (Section 5 "Token & Tool Efficiency" and Section 6 "Code Style & Quality") to:
  - Strictly prohibit raw `view_file` on `code_index.json` and `test_index.json`, mandating `inspect_ast.py find <symbol>` and `inspect_ast.py tests <target>`.
  - Strictly forbid `importlib.import_module` workarounds in production code.
  - Anchor an explicit in-flight **Anti-Loop Constraint**: If an agent is about to execute a `view_file` call on a file or line range it already inspected in the previous 2 turns without intervening edits, the call is strictly forbidden; the agent must pivot immediately to targeted CLI tools (`inspect_ast.py`, `grep_search`) or ask the user.
- [x] **AC5 (Skill Documentation Alignment):** Update `.agents/skills/inspect-ast/SKILL.md` to highlight the prohibition of viewing `code_index.json` directly and provide clear examples for `find`.
- [x] **AC6 (Efficiency Audit Heuristic & Loop Detection):** Update `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` to:
  - Flag direct `view_file` inspections of `code_index.json` or `test_index.json`.
  - Detect repetitive inspection loops (e.g. 3+ consecutive `view_file` calls targeting identical line ranges or identical files without intervening edits) and report them as friction loops.
  - Add accompanying unit tests in `tests/skills/test_analyze_task_efficiency.py`.
- [x] **AC7 (QA Gate):** All compliance tests and the complete QA suite (`run_qa.py`) pass cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages (WPs):

##### WP1: Guideline Definition & Automated Compliance Test for Static Import Integrity
- **Objective:** Forbid dynamic `importlib` calls and `__import__` in production framework code (`src/pacframework/`) and refactor existing dynamic import in `ArcadeAudioDriver`.
- **Guideline Rule:** `CDE-PYT-019` in `docs/engineering/guidelines/code/python_coding_guideline.md`.
  - **Rule Description:** Production source code must rely on explicit, static module imports. Using `importlib` (e.g. `importlib.import_module`) or `__import__` to resolve modules dynamically within framework logic is prohibited. Circular dependencies must be solved via protocol interfaces, dependency injection, or event-driven communication.
  - **Checklist Item:** `CDE-PYT-019-C-01` | Verify production code under `src/` contains zero dynamic `importlib` or `__import__` calls | Test | `tests/compliance/code/test_python_ast_rules.py::test_no_dynamic_importlib_in_production_code`
- **Codebase Clean-Up:**
  - In `src/pacframework/core/audio/driver.py`: Replace `importlib.import_module("arcade")` in `ArcadeAudioDriver.__init__` with top-level static `import arcade`.
- **Compliance Test Implementation:**
  - In `tests/compliance/code/test_python_ast_rules.py`:
    - Add `DynamicImportVisitor(ast.NodeVisitor)` scanning:
      - `ast.Import`: Any alias where `name == "importlib"` or starts with `"importlib."`.
      - `ast.ImportFrom`: Any module where `module == "importlib"` or starts with `"importlib."`.
      - `ast.Call`: Any call where `func.id == "__import__"` or an attribute call `importlib.import_module(...)`.
    - Test function `@pytest.mark.compliance("CDE-PYT-019-C-01") def test_no_dynamic_importlib_in_production_code()` iterating all `.py` files in `SRC_DIR` (`src/pacframework/`).
- **Source Files:**
  - `docs/engineering/guidelines/code/python_coding_guideline.md`
  - `src/pacframework/core/audio/driver.py`
  - `tests/compliance/code/test_python_ast_rules.py`

##### WP2: Prohibit Raw Index `view_file`, Enforce `inspect_ast.py find`, and Add In-Flight / Post-Mortem Loop Detection
- **Objective:** Stop token waste caused by reading `code_index.json` / `test_index.json` via `view_file`, enforce in-flight anti-loop behavior, and detect repetitive `view_file` call loops in audits.
- **Changes & Precise Text:**
  - **Update `.agents/AGENTS.md` (Section 5 "Token & Tool Efficiency"):**
    - Add explicit directive:
      ```markdown
      - **Mandatory AST-First Symbol Inspection (Strict Constraint):** ...
      - **Strict Prohibition of Raw Index File Reading:** It is strictly forbidden to use `view_file` on `docs/product/architecture/code_index.json` or `docs/product/architecture/test_index.json`. To resolve symbol locations, use `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>`. To find test cases, use `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py tests <target>`.
      - **In-Flight Anti-Loop Constraint:** Before executing `view_file`, verify your recent turns. If you are about to view the same file and overlapping/identical line ranges as in the previous 2 turns without intervening code edits, the call is strictly forbidden. You must pivot immediately (e.g. CLI inspect-ast, grep_search, or consult the user).
      ```
  - **Update `.agents/skills/inspect-ast/SKILL.md`:**
    - Add prominent `[!IMPORTANT]` alert in Section 1 and Section 2.C:
      ```markdown
      > [!IMPORTANT]
      > NEVER use `view_file` on `code_index.json`! The JSON index is over 15,000 lines long and will exhaust token limits or cause orientation loops. ALWAYS use `inspect_ast.py find <symbol>` instead.
      ```
  - **Update `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`:**
    - In `_process_tool_calls` / `_parse_transcript_lines`:
      - Track sequential `view_file` calls with arguments `(file_path, start_line, end_line)`.
      - If consecutive `view_file` calls target identical file & line ranges $\ge 3$ times without intervening edit tools, flag a loop:
        `[WARNING] Repetitive file inspection loop detected on '<file>' (identical range queried <N> times consecutively). Agent was caught in an orientation loop.`
      - Check for `code_index.json` or `test_index.json` in `file_view_counter` and output recommendation:
        `[RECOMMENDATION] Direct view_file calls on '<index>' detected (<N>x). Use 'inspect_ast.py find/tests' instead of reading raw index JSON files.`
  - **Update `tests/skills/test_analyze_task_efficiency.py`:**
    - Add test verifying that synthetic transcripts with repeated `view_file` calls generate the `[WARNING] Repetitive file inspection loop detected` warning.
    - Add test verifying that direct views of `code_index.json` generate the `[RECOMMENDATION] Direct view_file calls` recommendation.
- **Source Files:**
  - `.agents/AGENTS.md`
  - `.agents/skills/inspect-ast/SKILL.md`
  - `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`
  - `tests/skills/test_analyze_task_efficiency.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1: Guideline & Compliance Check**
  - [MODIFY] `docs/engineering/guidelines/code/python_coding_guideline.md`
  - [MODIFY] `src/pacframework/core/audio/driver.py`
  - [MODIFY] `tests/compliance/code/test_python_ast_rules.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/audio/test_driver.py`
- [x] **WP2: Prohibit Raw Index Inspection & Update Heuristics**
  - [MODIFY] `.agents/AGENTS.md`
  - [MODIFY] `.agents/skills/inspect-ast/SKILL.md`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`
  - [MODIFY] `tests/skills/test_analyze_task_efficiency.py`

### 3. Execution Log / Notes
- **WP1 (Guideline Definition & Automated Compliance Test for Static Import Integrity):**
  - Added rule `CDE-PYT-019` ("Static Import Integrity / No Dynamic Importlib Bypasses") to `docs/engineering/guidelines/code/python_coding_guideline.md` with good/bad examples and checklist item `CDE-PYT-019-C-01`.
  - Refactored `ArcadeAudioDriver` in `src/pacframework/core/audio/driver.py`: Replaced dynamic `importlib.import_module("arcade")` with top-level `import arcade` and cleaned up `self._arcade.stop_sound(player=handle)`. Updated unit test assertions in `tests/functional/unit/pacframework/core/audio/test_driver.py`.
  - Implemented `DynamicImportVisitor` and compliance test `@pytest.mark.compliance("CDE-PYT-019-C-01") def test_no_dynamic_importlib_in_production_code()` in `tests/compliance/code/test_python_ast_rules.py`. Verified that all production code under `src/` is free of dynamic imports.
- **WP2 (Prohibit Raw Index Reading, In-Flight Anti-Loop Constraint & Audit Heuristic):**
  - Updated `.agents/AGENTS.md` (Section 5 "Token & Tool Efficiency" and Section 6 "Code Style & Quality") with strict prohibition of `view_file` on `code_index.json` / `test_index.json`, the in-flight Anti-Loop Constraint, and static import integrity.
  - Updated `.agents/skills/inspect-ast/SKILL.md` with `[!IMPORTANT]` warnings and usage examples for `inspect_ast.py find` and `tests`.
  - Enhanced `TranscriptAnalyzer` in `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` with tracking for consecutive identical `view_file` queries ($\ge 3$ consecutive queries without intervening edits reported as `[WARNING] Repetitive file inspection loop`) and direct recommendations when `code_index.json` or `test_index.json` are read via `view_file`.
  - Added comprehensive unit tests in `tests/skills/test_analyze_task_efficiency.py` covering both index recommendations and loop warning detection.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **WP1 Compliance Test:** `poetry run pytest tests/compliance/code/ -v`
- [x] **WP2 Skill Unit Tests:** `poetry run pytest tests/skills/test_analyze_task_efficiency.py -v`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Zero occurrences of dynamic `importlib` in `src/pacframework/`.
- [x] Efficiency audit flags direct index reads and inspection loops.
- [x] All 70 compliance tests pass cleanly.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework) - 475 passed in 22.10s (94% coverage)
  [PASS]  Pytest Compliance (Framework) - 70 passed in 13.65s
  [PASS]  Pytest Agent Skills           - 20 passed
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
  [PASS]  Pytest Functional (Demo Game) - 3 passed in 4.62s
  [PASS]  Pytest Compliance (Demo Game) - 4 passed in 1.41s
========================================================================
  All checks passed! (66.42s elapsed)
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip conversation log folder to `TASK-136-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
