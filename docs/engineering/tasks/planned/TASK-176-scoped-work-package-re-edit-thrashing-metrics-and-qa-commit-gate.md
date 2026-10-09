---
id: TASK-176
title: scoped-work-package-re-edit-thrashing-metrics-and-qa-commit-gate
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Differentiate between intentional cross-work-package progression and true rework by scoping re-edits to commit windows, and mandate per-WP commit and QA gates."
tags: [task, harness_optimization, efficiency, re-edits, git-workflow, qa-gate, work-packages]
---

# TASK-176: Scoped Work Package Re-Edit Thrashing Metrics and QA Commit Gate

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [docs/engineering/guidelines/workflow/task_workflow_guideline.md](../../guidelines/workflow/task_workflow_guideline.md)
  - Active Guidelines: [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md)
  - Lessons Learned: [docs/engineering/lessons_learned.md](../../lessons_learned.md) (`LL-TSK-001`, `LL-IMP-004`)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `734628b2-3990-4a58-a33b-67f8a1c78cff`
  - **Design & Thought Log:** [TASK-176-thoughts.md](../../../scratch/TASK-176-thoughts.md)
  - **Execution Logs Archive:** [TASK-176-logs.zip](./TASK-176-logs.zip)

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
Currently, the task efficiency parser (`log_parser.py`) tracks file re-edits globally across the entire session transcript (`re_edited_files_count = sum(1 for turns in file_edit_turns.values() if len(turns) >= 2)`). When a task is cleanly structured into sequential Work Packages (e.g. WP1 adds schema/types, WP2 integrates logic, WP3 updates configuration/tests), touching the same file across separate work packages is counted as "Edit Thrashing / Rework", penalizing good engineering practices.
Furthermore, delaying QA and git commits until the very end of a task causes errors from earlier WPs to compound, producing multi-file thrashing and distorting efficiency metrics.
The goal of this task is to:
1. Scope re-edit thrashing detection to commit/work-package windows, accurately isolating true rework (trial-and-error retries within a WP) from planned cross-package progression.
2. Formulate and mandate a per-Work-Package commit and verification policy in workflow guidelines and agent skills (evaluating whether targeted preflight/tests or full QA runs should gate each WP commit).

### 2. Functional & Technical Acceptance Criteria
- [ ] `log_parser.py` scopes re-edit tracking to commit boundaries (or explicit work package boundaries).
  - A file modified in Turn X (committed in WP1) and modified again in Turn Y (committed in WP2) is NOT counted as thrashing / re-edit if each commit window touched the file only once.
  - A file modified across $\ge 2$ separate turns *within the same commit window* is identified and counted as genuine rework / edit thrashing.
- [ ] Task guidelines (`docs/engineering/guidelines/workflow/task_workflow_guideline.md`) and implementation skills (`.agents/skills/implement-task/SKILL.md`) establish a clear policy:
  - Every Work Package (`WP1`, `WP2`, ...) must conclude with targeted verification and an atomic Git commit.
  - Discussion & resolution documented: Define whether per-WP commits require targeted tests + preflight (`run_qa.py --preflight`) vs. full `run_qa.py`, ensuring later WPs do not inherit hidden regressions that trigger thrashing.
- [ ] Unit tests for `log_parser.py` verify both intra-WP re-edits (flagged) and inter-WP progression across commits (not flagged).
- [ ] Full QA gate (`run_qa.py`) passes cleanly with no regressions in efficiency reporting or dashboards.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Target Files:**
  - `.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
  - `.agents/skills/analyze-task-efficiency/tests/test_log_parser.py` (or unit test suite)
  - `docs/engineering/guidelines/workflow/task_workflow_guideline.md`
  - `.agents/skills/implement-task/SKILL.md`
- **Design Decisions & Options to Resolve During Review:**
  - **Re-Edit Window Boundary:**
    - *Option A (Commit-based):* Reset active file edit turn tracking upon detecting a successful `git commit` command in transcript entries.
    - *Option B (WP Marker + Commit):* Detect explicit WP transitions (`WP1 -> WP2`) alongside git commits.
  - **Per-WP QA Verification Gate:**
    - Fast mode: `pytest <target> + run_qa.py --preflight` before each WP commit; monolithic `run_qa.py` at task completion.
    - Thorough mode: Require full `run_qa.py` (or fast full test run) before each WP commit to prevent cross-package cascading failures.
- **Work Packages:**
  - **WP1: Scoped Re-Edit Calculation in `log_parser.py`**
    - Refactor `_parse_transcript_lines` to track file edits per commit window.
    - Accumulate true intra-window rework occurrences into `re_edited_files_count`.
  - **WP2: Test Suite Coverage for Scoped Re-Edits**
    - Add synthetic transcript tests verifying that multi-commit sequential edits do not register as thrashing, while multi-turn edits within a single commit window do.
  - **WP3: Workflow Guidelines & Skill Updates**
    - Update `task_workflow_guideline.md` and `implement-task/SKILL.md` to formalize the per-WP commit rule and verification standards.
  - **WP4: Verification & QA Gate**
    - Run targeted tests and execute `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Task Efficiency Analyzer & Workflow**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/log_parser.py`
  - [MODIFY] `docs/engineering/guidelines/workflow/task_workflow_guideline.md`
  - [MODIFY] `.agents/skills/implement-task/SKILL.md`

#### Test Code Changes
- [ ] **Unit Tests**
  - [NEW/MODIFY] `.agents/skills/analyze-task-efficiency/tests/test_log_parser.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest .agents/skills/analyze-task-efficiency/tests/`
- [ ] **Full Static & QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Module size limits enforced ($\le 400$ LOC).

### 3. Test & Verification Output
```bash
# Output of run_qa.py
```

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
- [ ] Zip conversation log folder to `TASK-176-logs.zip`.
- [ ] Update execution logs archive link.
- [ ] Commit task documentation and code.
