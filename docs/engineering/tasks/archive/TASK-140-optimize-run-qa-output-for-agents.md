---
id: TASK-140
title: Optimize QA Runner Output for Agent Parsing and Token Efficiency
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: Streamline and structure run_qa.py output for agents by suppressing verbose pass noise, surfacing condensed summaries when green, and providing structured machine-readable error diagnostics upon failures.
tags: [task, qa, tooling, run-qa, token-efficiency, agent-optimization]
conversation_id: "02e916ba-8720-42c6-a2ea-1ee85d634578"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-140: Optimize QA Runner Output for Agent Parsing and Token Efficiency

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Agent Efficiency)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `02e916ba-8720-42c6-a2ea-1ee85d634578`
  - **Design & Thought Log:** [TASK-140-thoughts.md](../../../scratch/TASK-140-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-140-logs.zip](./TASK-140-logs.zip) (Created during archiving)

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
Currently, `run_qa.py` streams hundreds of lines of passing pytest dot lines, deprecation warnings (e.g. ctypes in pyglet), and verbose tool output into the terminal stream. When an agent runs `run_qa.py`, this floods the conversation context with thousands of unnecessary tokens. In failure cases, the critical error details are often buried under extensive warning banners and passing lines.

The goal of this task is to make token-optimized, agent-friendly output the **unconditional DEFAULT** of `run_qa.py`, while ensuring 100% data availability via an automatic raw log file:
1. **Raw Log File Persistence:** Every run automatically appends/writes the complete raw unbuffered stdout/stderr of all executed checks to a persistent log file (`build/qa_last_run.log`). The path to this file is printed at the end of the run so agents or humans can inspect it if edge cases require deep debugging.
2. **Default Clean/Compact Execution:** By default (without flags), `run_qa.py` silences passing noisy streaming output. When all checks pass, it prints only the compact high-signal summary table (<25 lines).
3. **Default Parsed Error Diagnostics:** In case of failure, no re-run with special flags is required! Dedicated parsers for each tool (Pytest, Pyright, Ruff, Coverage) immediately extract and format the exact failure locations, failing test names/assertions, or type-check errors into a standardized, compact diagnostic block.
4. **Dedicated Tool Parsers:**
   - **Pytest Parser:** Strips out passing progress dots and Pyglet/Python deprecation warnings; extracts the failing test IDs, assertion errors, and the `short test summary info`.
   - **Pyright Parser:** Extracts only concrete error diagnostics (`file:line:col - error: message`) and omits scan headers, statistics, and warning noise.
   - **Ruff Parser:** Extracts concise violation lines for linting (`file:line:col - [RULE] message`) and lists affected files for formatting failures.
   - **Coverage Parser:** When coverage drops below threshold (<90%), reports only the offending files and their missing line ranges, omitting the giant passing table.
5. **Structured JSON Mode (`--json`):** An optional `--json` flag formats the QA run results into structured machine-parsable JSON for automation and tools.
6. **Verbose Escape Hatch (`--verbose`):** A `--verbose` flag is available for humans who explicitly wish to view raw uncensored stream output and third-party warnings.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Raw Log File:** Every execution writes full uncensored command output to `build/qa_last_run.log`.
- [ ] **Compact by Default (Green Runs):** Running `poetry run python run_qa.py` without arguments produces no verbose stdout dumps on passing checks, outputting only a clean, ~15-25 line summary.
- [ ] **First-Run Parsed Failure Diagnostics:** If any check fails during the standard run, `run_qa.py` immediately outputs a curated, condensed failure diagnostic block for the failed tool(s) without needing a re-run with extra flags.
- [ ] **Dedicated Tool Parsers:**
  - `parse_pytest_output(raw: str) -> str`: Isolates failures, assertion details, and `short test summary info`; eliminates spammy deprecation warnings and progress dots.
  - `parse_pyright_output(raw: str) -> str`: Isolates `error:` lines and location pointers, omitting file counts and scanner stats.
  - `parse_ruff_output(raw: str) -> str`: Isolates actionable lint violation listings and formatting diffs.
- [ ] **Optional Structured JSON Flag (`--json`):** Emits structured JSON containing overall status, elapsed duration, log file path, and per-check results with parsed error details.
- [ ] **Verbose Flag (`--verbose`):** Raw unbuffered/unfiltered stdout/stderr output can be requested via `--verbose`.
- [ ] **Unit Tests for QA Parsers & Runner:** Comprehensive unit tests in `tests/functional/unit/test_run_qa.py` verifying all tool parsers, default brevity, and failure extraction.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Symbol Contracts:**
  - **WP1: Dedicated Tool Output Parsers in `run_qa.py`**
    - Source: `run_qa.py`
    - Functions:
      - `parse_pytest_output(*, raw: str) -> str`:
        - Matches failure sections (`FAILURES`, `ERRORS`) and captures test failure frames and assertions while skipping Pyglet/Pydantic warnings.
        - Captures `=== short test summary info ===` section.
      - `parse_pyright_output(*, raw: str) -> str`:
        - Filters lines matching regex `r".+:\d+:\d+ - error: .+"` and the summary line `r"\d+ errors?, \d+ warnings?"`.
      - `parse_ruff_output(*, raw: str) -> str`:
        - For lint: extracts lines matching `r".+:\d+:\d+: [A-Z0-9]+ .+"`.
        - For format: extracts lines indicating files that need reformatting (e.g. `r"Would reformat: .+"` or `r".+ would be reformatted"`).
    - Unit Tests: `tests/functional/unit/test_run_qa.py` testing each parser against realistic raw stdout/stderr fixtures.
  - **WP2: Output Buffering, Raw Log Persistence & Diagnostic Rendering**
    - Source: `run_qa.py`
    - Data Models:
      - Update `CheckResult`:
        ```python
        @dataclass
        class CheckResult:
            name: str
            passed: bool
            return_code: int
            raw_output: str = ""
            diagnostics: str | None = None
        ```
    - Raw Log Engine:
      - Ensure directory `build/` exists.
      - Write timestamped execution log to `build/qa_last_run.log`.
    - Modify `run_check`:
      - Execute with `subprocess.run(..., capture_output=True, text=True)`.
      - If `--verbose`, print raw stdout/stderr in real-time.
      - If check fails (`return_code != 0`), route `raw_output` through the respective tool parser and print a standardized diagnostic block:
        ```text
        ------------------------------------------------------------------------
        [DIAGNOSTIC] <check_name> (Return Code: <rc>)
        ------------------------------------------------------------------------
        <parsed_diagnostics>
        ------------------------------------------------------------------------
        ```
    - Support `--json` CLI argument:
      - Outputs a single JSON payload to stdout:
        ```json
        {
          "passed": true,
          "elapsed_seconds": 12.34,
          "log_file": "build/qa_last_run.log",
          "checks": [
            {
              "name": "Ruff Lint Check (Framework)",
              "passed": true,
              "return_code": 0,
              "diagnostics": null
            }
          ]
        }
        ```
  - **WP3: Verification, Preflight Integration & QA Gate**
    - Ensure preflight checks (`--preflight`) also benefit from output optimization and logging.
    - Write unit tests in `tests/functional/unit/test_run_qa.py` covering parser logic, `CheckResult` data model, and CLI flag handling.
    - Validate with `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: QA Tooling**
  - [MODIFY] `run_qa.py` (Added `parse_ruff_output`, `parse_pyright_output`, `parse_pytest_output`, `parse_coverage_output`, raw log file output to `build/qa_last_run.log`, `--json`, and `--verbose` support; muted passing command spam by default).

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Script Tests**
  - [NEW] `tests/scripts/test_run_qa.py` (Added 9 tests verifying `CheckResult` data model, ruff/pyright/pytest/coverage parser behavior and clean runs).

### 3. Execution Log / Notes
- Output parsers built and verified with unit tests.
- By default (no flags), passing output streams are silenced while preserving full raw logs in `build/qa_last_run.log`.
- In case of failure, dedicated parser diagnostic blocks are rendered immediately on the first run.
- Tests for runner scripts placed under `tests/scripts/test_run_qa.py` in compliance with `CDE-TST-012-C-01`.
- Tested `--preflight`, `--json`, and full `run_qa.py`. Token consumption for agent runs is drastically reduced (from >500 lines to ~25 lines on clean runs).

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Runner Tests:** `poetry run pytest tests/scripts/test_run_qa.py`
- [x] **Static Code Analysis & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Zero positional arguments policy enforced (`*` in parser functions and data helpers).
- [x] All public functions type-annotated and documented with Google-style docstrings.
- [x] Output by default is token-optimized (<25 lines on full pass).
- [x] Full uncensored logs always written to `build/qa_last_run.log`.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (64.55s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
  [PASS]  Pytest Repository Scripts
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
  AGENT HAND-OFF DIRECTIVE:
  - DO NOT commit or push changes automatically.
  - DO NOT finalize or archive the task.
  - Present test results and changed files to the user for manual review.
  - Await explicit user confirmation before proceeding.
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-140-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
