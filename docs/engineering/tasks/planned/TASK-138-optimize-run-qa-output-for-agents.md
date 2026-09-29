---
id: TASK-138
title: Optimize QA Runner Output for Agent Parsing and Token Efficiency
type: task
status: planned
task_type: FEATURE_IMPLEMENTATION
description: Streamline and structure run_qa.py output for agents by suppressing verbose pass noise, surfacing condensed summaries when green, and providing structured machine-readable error diagnostics upon failures.
tags: [task, qa, tooling, run-qa, token-efficiency, agent-optimization]
conversation_id: "b489818e-42b9-47ac-a1cb-aeec816a9705"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-138: Optimize QA Runner Output for Agent Parsing and Token Efficiency

## metadata
- **Status:** PLANNED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b489818e-42b9-47ac-a1cb-aeec816a9705`
  - **Design & Thought Log:** [TASK-138-thoughts.md](../../../scratch/TASK-138-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-138-logs.zip](./TASK-138-logs.zip) (Created during archiving)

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
The goal of this task is to make token-optimized, agent-friendly output the **unconditional DEFAULT** of `run_qa.py`:
1. **Default Clean/Compact Execution:** By default (without any special flags), `run_qa.py` silences passing noisy streaming output. When all checks pass, it prints only the compact high-signal summary table (<20 lines).
2. **Default Parsed Error Diagnostics:** In case of failure, no re-run with special flags is required! Dedicated parsers for each tool (Pytest, Pyright, Ruff) immediately extract and format the exact failure locations, failing test names/assertions, or type-check errors into a compact, easily digestible block.
3. **Dedicated Tool Parsers:**
   - **Pytest Parser:** Strips out passing progress dots and Pyglet/Python warnings; extracts the failing test IDs, assertion errors, and the `short test summary info`.
   - **Pyright Parser:** Extracts only the concrete error diagnostics (file, line, error message) and omits info/verbose headers.
   - **Ruff Parser:** Extracts concise violation lines (`file:line:col: RULE message`).
4. **Structured JSON Mode (`--json`):** An optional `--json` flag formats the QA run results into structured machine-parsable JSON for automation and tools.
5. **Verbose Escape Hatch (`--verbose`):** A `--verbose` flag is available for humans who explicitly wish to view raw uncensored stream output and third-party warnings.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Compact by Default (Green Runs):** Running `poetry run python run_qa.py` without arguments produces no verbose stdout dumps on passing checks, outputting only a clean, ~15-20 line summary.
- [ ] **First-Run Parsed Failure Diagnostics:** If any check fails during the standard run, `run_qa.py` immediately outputs a curated, condensed failure diagnostic for the failed tool(s) without needing a re-run with extra flags.
- [ ] **Dedicated Tool Parsers:**
  - `parse_pytest_errors(output: str) -> str`: Isolates failures, assertion details, and test failure lines; eliminates spammy deprecation warnings and progress dots.
  - `parse_pyright_errors(output: str) -> str`: Isolates `error:` lines and location pointers.
  - `parse_ruff_errors(output: str) -> str`: Isolates actionable lint/format violation listings.
- [ ] **Optional Structured JSON Flag (`--json`):** Emits structured JSON containing overall status, duration, and per-check results with parsed error details.
- [ ] **Verbose Flag (`--verbose`):** Raw unbuffered/unfiltered stdout/stderr output can be requested via `--verbose`.
- [ ] **Unit Tests for QA Parsers & Runner:** Comprehensive unit tests in `tests/functional/unit/test_run_qa.py` verifying all tool parsers, default brevity, and failure extraction.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files & Symbol Contracts:**
  - **WP1: Dedicated Tool Output Parsers in `run_qa.py`**
    - Source: `run_qa.py`
    - Functions: `parse_pytest_output(raw: str) -> str`, `parse_pyright_output(raw: str) -> str`, `parse_ruff_output(raw: str) -> str`.
    - Unit Tests: `tests/functional/unit/test_run_qa.py` testing each parser against representative raw tool outputs.
  - **WP2: Default Execution Buffering & Diagnostic Output Engine**
    - Source: `run_qa.py`
    - Update `CheckResult` to store `raw_output: str` and `parsed_diagnostics: str | None`.
    - Modify `run_check` to capture output silently by default; only execute and render the appropriate tool parser when `returncode != 0`.
    - Support `--json` flag for machine-level integration.
    - Support `--verbose` flag as the opt-in raw streaming mode.
  - **WP3: Verification, Preflight Integration & QA Gate**
    - Tests: `tests/functional/unit/test_run_qa.py`
    - Verification: Test both passing runs (compact summary only) and synthetic failing runs (checking parsed error output without extra flags).
    - Run `poetry run python run_qa.py` to ensure QA passes cleanly.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: QA Tooling**
  - [MODIFY] `run_qa.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/functional/unit/test_run_qa.py`

### 3. Execution Log / Notes
*(To be populated during execution)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Runner Tests:** `poetry run pytest tests/functional/unit/test_run_qa.py`
- [ ] **Static Code Analysis & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero positional arguments policy enforced.
- [ ] All public functions type-annotated and documented with Google-style docstrings.
- [ ] Output under `--agent` / `--quiet` is token-optimized (<30 lines on full pass).

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon completion
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-138-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
