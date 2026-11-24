---
id: TASK-273
title: Use Working-Tree Content Hash for Deterministic QA Stamp Validation
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-273: Use Working-Tree Content Hash for Deterministic QA Stamp Validation."
tags: [task, harness_optimization]
---

# TASK-273: Use Working-Tree Content Hash for Deterministic QA Stamp Validation

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [task_workflows.md](../../harness/task_workflows.md) (`HRN-TSK-001` Section 3 `--stage archive` QA Stamp)
  - Bug Report: Observed during [TASK-271](../archive/TASK-271-prioritize-native-ast-inspector-mcp-tools-over-cli-subprocesses.md) finalization — committing already-tested working-tree edits after `run_qa.py` caused `TSK-ARCH-006` (`git_head` comparison) to force a redundant 2nd full QA run.
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `109e03a0-5f50-421c-aafb-ba36d1f4e818`
  - **Implementation Conversation ID:** `109e03a0-5f50-421c-aafb-ba36d1f4e818`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-273-thoughts.md](../../../scratch/TASK-273-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-273-preparation-logs.zip](./TASK-273-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-273-logs.zip](./TASK-273-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-273-retro-logs.zip](./TASK-273-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Eliminate unnecessary full `run_qa.py` re-runs during `finalize-task` when already-tested working-tree changes are committed after `run_qa.py` passes, while still strictly catching any real post-QA code or test edits (committed or uncommitted). Extend `build/qa_last_run.json` to stamp a deterministic SHA-256 `content_hash` over all non-exempt repository files (sharing the same ignore list as `TSK-ARCH-006`), and update `tools/ase_compliance/governance/` (`TSK-ARCH-006`) to validate `current_hash == qa_stamp["content_hash"]` instead of relying solely on `git_head` commit movement.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Deterministic Content Hash Computation):** A shared `compute_qa_content_hash(*, repo_root: Path) -> str` helper produces a deterministic SHA-256 hex digest over all non-exempt repository files (tracked and untracked non-ignored files), incorporating relative POSIX paths and file bytes so edits, additions, deletions, and renames change the hash, while changes to exempt bookkeeping paths (`docs/engineering/tasks/`, `docs/engineering/lessons_learned.md`, `notes.txt`, and `run_qa.py`-generated index/graph files under `docs/product/architecture/`) leave the hash unchanged.
- [x] **AC2 (QA Stamp Emits `content_hash`):** `tools.runqa.cli.write_qa_stamp(...)` writes `"content_hash": "<sha256>"` into `build/qa_last_run.json` alongside `"mode"`, `"passed"`, `"timestamp"`, and informational `"git_head"`.
- [x] **AC3 (Commit-Invariant Archive Validation):** `TSK-ARCH-006` (`_validate_qa_stamp`) validates `build/qa_last_run.json` by comparing `compute_qa_content_hash(repo_root=repo_root) == data["content_hash"]`: committing already-tested working-tree files passes without requiring a second QA run, while any post-QA edit, addition, deletion, or rename of a non-exempt file (committed or uncommitted) or a missing/empty `content_hash` fails `TSK-ARCH-006`.
- [x] **AC4 (Documentation, Audit & Full QA Gate):** `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001` Section 3) documents the `content_hash` contract, unit tests cover both hashing and archive stamp validation, an independent read-only subagent audit passes, and `poetry run python run_qa.py` passes with $\ge 90\%$ coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
<!-- 
Architecture and design decisions must be clarified during the review phase. 
This prevents the agent or developer from making ad-hoc structural decisions during implementation.
If a decision affects the global architecture, write an ADR first or update the global Guidelines.
-->
#### Target Friction / Governance Scope
- **Source / Trigger:** `TASK-271` finalization friction (`TSK-ARCH-006` false-stale QA stamp after committing already-tested code edits) & `HRN-TSK-001` Section 3 (`build/qa_last_run.json`).
- **Affected Skills / Scripts / Rules:** `tools/ase_compliance/governance/task/qa_hash.py` (new), `tools/ase_compliance/governance/task/archive_checks.py`, `tools/runqa/cli.py`, `docs/engineering/harness/task_workflows.md`, `tests/tools/ase_compliance/test_qa_stamp_hash.py` (new), `tests/tools/ase_compliance/test_task_governance.py`, `tests/tools/runqa/test_cli.py`.

- **Data Model Changes:**
  - `build/qa_last_run.json` schema adds required field `"content_hash": "<64-char sha256 hex>"` alongside `"mode"`, `"passed"`, `"timestamp"`, and informational `"git_head"`.

- **Interface & API Changes:**
  - New module `tools/ase_compliance/governance/task/qa_hash.py`:
    - `AUTO_GENERATED_BOOKKEEPING: tuple[str, ...]` (relocated from `archive_checks.py` as single source of truth).
    - `is_bookkeeping_path(*, rel_path: str) -> bool`: Returns `True` for `docs/engineering/tasks/` paths and `AUTO_GENERATED_BOOKKEEPING` entries.
    - `compute_qa_content_hash(*, repo_root: Path) -> str`: Computes deterministic SHA-256 hex digest over sorted non-exempt repository files.
  - `tools/runqa/cli.py`:
    - `write_qa_stamp(*, mode: str, passed: bool, stamp_path: Path = STAMP_FILE_PATH, repo_root: Path | None = None) -> Path`: Resolves effective root (`repo_root or Path.cwd()`), computes `content_hash = compute_qa_content_hash(repo_root=effective_root)`, and persists it in `payload["content_hash"]`.
  - `tools/ase_compliance/governance/task/archive_checks.py`:
    - `_validate_qa_stamp(*, repo_root: Path, issues: list[ValidationIssue]) -> None`: Verifies `mode == "full"`, `passed is True`, non-empty string `content_hash`, and `compute_qa_content_hash(repo_root=repo_root) == content_hash`. Removes legacy `git diff` / `git status` staleness logic and duplicate `_AUTO_GENERATED_BOOKKEEPING` / `_is_bookkeeping_path` definitions.

- **Design Decisions & Patterns:**
  - **Single Source of Truth & Clean Dependency Direction:** `qa_hash.py` lives under `tools/ase_compliance/governance/task/` with stdlib-only imports (`hashlib`, `pathlib`, `subprocess`). Both `archive_checks.py` and `tools/runqa/cli.py` import from `qa_hash.py`, preventing ignore-list drift and avoiding circular dependencies.
  - **Deterministic File Discovery:** Uses `git ls-files --cached --others --exclude-standard -z` (respects `.gitignore`, covers tracked + untracked non-ignored files, handles special characters safely, skips deleted files via `is_file()`). Falls back to `repo_root.rglob("*")` (skipping `.git`, `build`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.venv`) when `repo_root` is not a git repository (e.g. isolated `tmp_path` unit tests).
  - **Hash Framing:** Sorted normalized POSIX relative paths; for each existing non-bookkeeping file, feed `f"{rel_posix}\0{len(raw_bytes)}\0".encode("utf-8") + raw_bytes` into `hashlib.sha256()`. Captures content edits, additions, deletions, and renames unambiguously.
  - **No Legacy Fallback Shim:** Missing or empty `content_hash` in `build/qa_last_run.json` fails `TSK-ARCH-006` directly with guidance to re-run `poetry run python run_qa.py`. `git_head` remains informational metadata only.

- **Declarative Overrides & Behavior Suppression:** None (read-only governance/hashing tooling).

- **Target Files & Work Packages:**
  - [x] **WP1: Shared Content Hasher, QA Stamp Writer & Archive Validator**
    - Source: `tools/ase_compliance/governance/task/qa_hash.py` (new), `tools/ase_compliance/governance/task/archive_checks.py`, `tools/runqa/cli.py`
    - Tests: `tests/tools/ase_compliance/test_qa_stamp_hash.py` (new), `tests/tools/ase_compliance/test_task_governance.py`, `tests/tools/runqa/test_cli.py`
    - Gate: `poetry run pytest tests/tools/runqa/ tests/tools/ase_compliance/test_qa_stamp_hash.py tests/tools/ase_compliance/test_task_governance.py` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Harness Specification Sync, Subagent Audit & Full QA Gate**
    - Docs: `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001` Section 3)
    - Verification: Independent read-only `research` subagent audit against AC1–AC4 + `poetry run python run_qa.py` -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/governance/task/qa_hash.py` | Source | 0 (new) | +90 | Keep (new dedicated shared module) |
  | `tools/ase_compliance/governance/task/archive_checks.py` | Source | 289 | -20 | Keep (shrinks by removing git diff/status logic) |
  | `tools/runqa/cli.py` | Source | 121 | +5 | Keep |
  | `tests/tools/ase_compliance/test_qa_stamp_hash.py` | Test | 0 (new) | +130 | Keep (new dedicated test file; avoids pushing `test_task_governance.py` >500 LOC) |
  | `tests/tools/ase_compliance/test_task_governance.py` | Test | 464 | +5 | Keep (minimal stamp fixture sync only; remains <500 LOC) |
  | `tests/tools/runqa/test_cli.py` | Test | 104 | +15 | Keep |
- **ADR Reference:** None

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).
*(If deviations were necessary, document them here explicitly with justification)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1 — Shared QA Content Hasher, Stamp Writer & Archive Validator**
  - [NEW] [qa_hash.py](file:///c:/ieu/projects/pointAndClick/tools/ase_compliance/governance/task/qa_hash.py) — Added `AUTO_GENERATED_BOOKKEEPING`, `is_bookkeeping_path`, and `compute_qa_content_hash`.
  - [MODIFY] [cli.py](file:///c:/ieu/projects/pointAndClick/tools/runqa/cli.py) — Extended `write_qa_stamp` to persist deterministic `content_hash`.
  - [MODIFY] [archive_checks.py](file:///c:/ieu/projects/pointAndClick/tools/ase_compliance/governance/task/archive_checks.py) — Replaced `git diff`/`git status` staleness logic in `_validate_qa_stamp` with strict `content_hash` comparison.
- [x] **WP2 — Harness Specification Sync**
  - [MODIFY] [task_workflows.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/harness/task_workflows.md) — Updated `HRN-TSK-001` Section 3 (`Deterministic QA Stamp`) to specify the `content_hash` contract.

#### Test Code Changes (New & Modified Tests)
- [x] **WP1 — Unit Tests**
  - [NEW] [test_qa_stamp_hash.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_qa_stamp_hash.py)
  - [MODIFY] [test_task_governance.py](file:///c:/ieu/projects/pointAndClick/tests/tools/ase_compliance/test_task_governance.py)
  - [MODIFY] [test_cli.py](file:///c:/ieu/projects/pointAndClick/tests/tools/runqa/test_cli.py)
  - [MODIFY] [test_finalize_task_multiphase.py](file:///c:/ieu/projects/pointAndClick/tests/skills/test_finalize_task_multiphase.py) — Updated synthetic `build/qa_last_run.json` fixture to include `content_hash`.

### 3. Execution Log / Notes
- **WP1:** Implemented `qa_hash.py` (using `git ls-files --cached --others --exclude-standard -z` with non-git `rglob` fallback and `build/` + `docs/engineering/tasks/` + auto-generated index exclusions), wired into `tools/runqa/cli.py` and `tools/ase_compliance/governance/task/archive_checks.py`, and added unit tests covering commit-invariance, post-QA edits/adds/deletes/renames, bookkeeping exemptions, and missing/empty `content_hash`. Committed atomically (`b02f072d`) after 47 targeted tests and `--preflight` passed.
- **WP2 & Independent Subagent Audit (`b6a6fd35-13ad-4657-878e-45db37b9a746`):** Synced `docs/engineering/harness/task_workflows.md` (`HRN-TSK-001` Section 3). Independent read-only `research` subagent returned **AUDIT VERDICT: PASS** across AC1–AC4 and code quality; applied two minor hardening improvements suggested by the audit (`OSError` fallback in `qa_hash._discover_repo_files` and `isinstance(data, dict)` guard in `archive_checks._validate_qa_stamp`).

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted QA stamp & skill suites (`47 + 7 passed`) + full `run_qa.py` pytest suites -> `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (180.57s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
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
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 44 agent steps
- **Phases (Tools & Turns):** Prep: 38 tools (5 user turns) | Impl: 62 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 15 calls (before first code edit) | Prep Orient: 38 calls
- **Total Tool Invocations:** 100
- **Top Tools:** `edit_file`: 26 (26.0%), `read_file`: 24 (24.0%), `update_focus`: 17 (17.0%), `run_command`: 15 (15.0%), `call_mcp_tool`: 8 (8.0%)
- **Code Churn:** +381 / -214 lines (Net: +167, Total: 595 across 10 files)
- **Read-to-Write Ratio:** 1.80 | **AST-to-View Ratio:** 0.33 | **Targeted Inspection Ratio:** 0.38

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (15 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Extensive file inspections (24 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Skill Test Fixture Coverage on Harness Schema Changes:** When extending required fields in harness contracts (`build/qa_last_run.json`), grep/check synthetic fixtures under `tests/skills/` as well as `tests/tools/` before running the full QA suite to avoid late single-test failures.
- **Self-Excluding Build Artifacts in Content Hashers:** Always exclude `build/` inside the shared QA content hasher itself (not only via `.gitignore`) so isolated `git init` unit tests without a `.gitignore` do not self-invalidate when writing `build/qa_last_run.json`.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-273-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

