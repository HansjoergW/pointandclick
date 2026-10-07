---
id: TASK-168
title: Automated Task Retrospective and Lessons Learned Lifecycle in Finalize-Task
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: Enhance finalize-task to execute automated retrospectives via analyze-task-efficiency, inject Section IV (Retrospective) into the archived task, and curate persistent categorized recommendations in lessons_learned.md.
tags: [task, retrospective, finalize-task, lessons-learned, analyze-efficiency, harness-optimization]
conversation_id: "98ad305a-e13e-40c4-8d79-59ba49bea3e6"
references:
  requirement: null
  bug_report: null
  adr: null
---

# TASK-168: Automated Task Retrospective and Lessons Learned Lifecycle in Finalize-Task

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `98ad305a-e13e-40c4-8d79-59ba49bea3e6`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:** [TASK-168-logs.zip](./TASK-168-logs.zip) (Created during archiving)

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
When closing a task via `/finalize-task`, the process currently zips the session logs, moves the file to `archive/`, and generates background metrics, but lacks an immediate cognitive retrospective. The valuable insights gained during execution (such as inspection loops, prompt ambiguities, test friction, and architectural surprises) often vanish with the session unless manually noted. Furthermore, there is no standardized lifecycle to carry forward these learnings into future tasks before they are formally formalized into core guidelines.

The goal of this task is to:
1. Update `task_template.md` and active task documents with a structured **Section IV: Retrospective & Efficiency Analysis** (moving Post-Implementation & Archiving to Section V or integrating it cleanly).
2. Enhance `finalize_task.py` to automatically run `analyze_task_efficiency` upon log compression, extracting execution statistics (turns, ratios, hotspots, loops) and injecting a formatted retrospective block directly into Section IV of the task document before archiving.
3. Establish a standardized central repository for operational knowledge in `docs/engineering/lessons_learned.md` (or managing `learnings.md`), structured into 4 lifecycle categories:
   - *Task Creation & Scoping* (What to watch out for when planning/writing Section I)
   - *Task Review & Refinement* (What to verify during review)
   - *Design & Architecture Freeze* (What to clarify before coding)
   - *Implementation & Verification* (Pitfalls, tool habits, test mocks)
4. Create a dedicated skill (`manage-lessons-learned`) to query, record, and retire learnings when graduated into guidelines, and ensure onboarding/planning skills (`init-session`, `create-task`, `review-task`, `implement-task`) scan relevant lessons learned.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Task Template Update:**
  - `docs/engineering/tasks/task_template.md` includes:
    - `## IV. Retrospective & Efficiency Analysis`
      - `### 1. Quantitative Metrics` (Steps, Turns, Tool Breakdown, Read/Write Ratio, Effort-to-Churn Ratio)
      - `### 2. File Inspection Hotspots & Inspection Loops`
      - `### 3. Agent Takeaways & Process Learnings`
    - `## V. Post-Implementation & Archiving`
  - Update `test_tasks.py` compliance tests to validate the new structure without breaking legacy archived tasks.
- [ ] **Automated Retrospective Injection in `finalize_task.py`:**
  - When closing a task, `finalize_task.py` analyzes the zipped logs using `TranscriptAnalyzer`.
  - Automatically renders the metrics table, detected hotspots, and heuristic recommendations into Section IV of the task file before committing.
  - Automatically appends/updates candidate actionable lessons into `docs/engineering/lessons_learned.md`.
- [ ] **Central Categorized `docs/engineering/lessons_learned.md`:**
  - Structured cleanly into 4 distinct lifecycle sections:
    1. *Task Creation & Scoping*
    2. *Task Review & Refinement*
    3. *Design & Architecture Freeze*
    4. *Implementation & Verification*
  - Items contain status tracking (e.g. `[ACTIVE]`, `[GRADUATED -> CDE-XXX]`).
- [ ] **Dedicated Skill `manage-lessons-learned`:**
  - Implements `.agents/skills/manage-lessons-learned/SKILL.md` with helper commands for adding, reviewing, and graduating learnings.
- [ ] **Agent Skill Integration:**
  - `init-session`: Summarizes top recent active lessons learned.
  - `create-task`: Reminds agent to check *Task Creation* lessons.
  - `review-task`: Checks *Task Review* & *Architecture Freeze* lessons.
  - `implement-task`: Checks *Implementation & Verification* lessons.
- [ ] All new Python scripts and test modules strictly conform to $\le 400$ LOC (`CDE-PYT-018` / `CDE-TST-011`) and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Component Breakdown:**
  - `task_template.md`: Section IV added.
  - `finalize_task.py`:
    - After zipping transcript, invokes `TranscriptAnalyzer(archive_path=target_zip_file).analyze()`.
    - Invokes `format_retrospective_markdown(report)` from a dedicated formatter module.
    - Replaces or appends Section IV in `updated_content` before saving to archive.
    - Prompts or logs candidate entries for `lessons_learned.md`.
  - `docs/engineering/lessons_learned.md`:
    - Central document holding operational tips.
    - Tracked in Git, consulted dynamically by agents.
  - `.agents/skills/manage-lessons-learned/`:
    - Skill providing prompt instructions and CLI helper to scan or graduate items.
- **Target Files & Symbol Contracts:**
  - `docs/engineering/tasks/task_template.md` (MODIFY)
  - `.agents/skills/finalize-task/scripts/finalize_task.py` (MODIFY, ~40 lines diff)
  - `.agents/skills/analyze-task-efficiency/scripts/formatters.py` (MODIFY or NEW helper for section IV markdown)
  - `docs/engineering/lessons_learned.md` (NEW / migrate from `learnings.md`)
  - `.agents/skills/manage-lessons-learned/SKILL.md` (NEW)
  - `.agents/skills/init-session/SKILL.md` (MODIFY)
  - `tests/compliance/document/test_tasks.py` (MODIFY)
  - **WP1: Task Template & Retrospective Formatter**
    - Update `task_template.md` and implement markdown generator for Section IV.
  - **WP2: Finalize-Task Auto-Injection Engine**
    - Wire `TranscriptAnalyzer` to inject Section IV into the task file during finalization.
  - **WP3: Lessons Learned Repository & Skill**
    - Create `docs/engineering/lessons_learned.md` with the 4 lifecycle categories.
    - Create `manage-lessons-learned` skill and update `init-session`, `create-task`, `review-task`, and `implement-task`.
  - **WP4: Compliance & QA Gate**
    - Verify with `tests/compliance/document/test_tasks.py` and `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Script & Documentation Changes
- [ ] **Component: Task Retrospective & Lessons Learned Lifecycle**
  - [MODIFY] `docs/engineering/tasks/task_template.md`
  - [MODIFY] `.agents/skills/finalize-task/scripts/finalize_task.py`
  - [NEW] `docs/engineering/lessons_learned.md`
  - [NEW] `.agents/skills/manage-lessons-learned/SKILL.md`
  - [MODIFY] `.agents/skills/init-session/SKILL.md`
  - [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [MODIFY] `.agents/skills/review-task/SKILL.md`
  - [MODIFY] `.agents/skills/implement-task/SKILL.md`

#### Test Code Changes
- [ ] **Compliance & Script Tests**
  - [MODIFY] `tests/compliance/document/test_tasks.py`
  - [NEW] `tests/scripts/test_retrospective_formatter.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/compliance/document/test_tasks.py tests/scripts/test_retrospective_formatter.py`
- [ ] **Dry-Run Finalize:** Test Section IV injection on a synthetic task.
- [ ] **Full QA Check:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All new files remain strictly $\le 400$ LOC.
- [ ] Existing archived tasks remain compliant with `test_tasks.py`.

### 3. Test & Verification Output
*(To be populated during QA execution)*

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-168-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
