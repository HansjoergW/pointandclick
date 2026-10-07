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
When closing a task via `/finalize-task`, the process currently zips the session logs, moves the file to `archive/`, and generates background metrics, but lacks an immediate cognitive retrospective. The valuable insights gained during execution (such as inspection loops, prompt ambiguities, test friction, and architectural surprises) often vanish with the session unless manually noted. Furthermore, there is no closed feedback loop: operational learnings are neither quantified nor systematically tracked for recurrence, allowing identical agent friction patterns to repeat across tasks without detection or graduation into formal guidelines.

The goal of this task is to establish a closed-loop **Lessons Learned & Task Retrospective Lifecycle**:
1. Update `task_template.md` and active task documents with a structured **Section IV: Retrospective & Efficiency Analysis** (moving Post-Implementation & Archiving to Section V).
2. Enhance `finalize_task.py` to automatically analyze session logs via `TranscriptAnalyzer`, extract quantitative metrics, friction patterns, and candidate learnings, and inject a rendered retrospective block directly into Section IV of the task document before archiving.
3. Establish a standardized, structured repository in **`docs/engineering/lessons_learned.md`** categorized across 4 lifecycle stages (*Task Creation & Scoping*, *Task Review & Architecture Freeze*, *Implementation & Verification*, *Tooling & Agent Execution*).
4. Implement **Occurrence Counters & Ineffective Warning Detection**:
   - Each learning entry tracks `id` (e.g. `LL-IMP-001`), `status` (`ACTIVE | ESCALATE | GRADUATED`), `occurrences` (count of tasks hitting this issue), `last_seen_task`, and `tasks: [...]`.
   - **Good & Bad Examples:** Entries support optional Good/Bad code snippets or patterns (modeled after engineering guidelines) to eliminate ambiguity for coding agents.
   - **Escalation Threshold:** If a learning reaches $\ge 3$ occurrences while still `ACTIVE`, it is flagged as `[ESCALATE]`, signaling that passive documentation has failed to prevent the issue and an automated compliance test or hard guideline rule must be created.
5. Provide a dedicated skill and CLI helper (`manage-lessons-learned`) to record, query, increment, and graduate learnings, while updating workflow skills (`init-session`, `create-task`, `review-task`, `implement-task`, `query-task-history`, and `create-guideline-rule`) to close the feedback loop.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Task Template Structure Update:**
  - `docs/engineering/tasks/task_template.md` includes:
    - `## IV. Retrospective & Efficiency Analysis`
      - `### 1. Quantitative Metrics` (Steps, Turns, Tool Breakdown, Read/Write Ratio, Effort-to-Churn Ratio)
      - `### 2. File Inspection Hotspots & Friction Loops`
      - `### 3. Detected Recurrences & Lessons Evaluated`
      - `### 4. Actionable Lessons Learned for Repository`
    - `## V. Post-Implementation & Archiving`
  - Update `test_tasks.py` compliance tests to validate the new structure without breaking legacy archived tasks.
- [ ] **Automated Retrospective Injection in `finalize_task.py`:**
  - When closing a task, `finalize_task.py` analyzes the zipped logs using `TranscriptAnalyzer`.
  - Automatically renders the metrics table, detected hotspots, friction loops, and recurring issues into Section IV of the task file before committing.
  - Automatically parses `### 4. Actionable Lessons Learned for Repository` (or friction heuristics) and synchronizes them with `docs/engineering/lessons_learned.md` (incrementing counters for existing IDs or appending new drafts).
- [ ] **Structured Knowledge Base `docs/engineering/lessons_learned.md`:**
  - Standardized schema for all entries:
    - ID: `LL-<CAT>-<NNN>` (e.g. `LL-IMP-001`)
    - Header: Status tag `[ACTIVE]` | `[ESCALATE]` | `[GRADUATED -> <RULE-ID>]`
    - Tracking: `Occurrences: <int>`, `Last Seen: <TASK-ID>`, `Tasks: [<TASK-ID>, ...]`
    - Summary & Context: Why this happens.
    - Actionable Rule: Concrete instruction for future agents.
    - Good / Bad Examples (Optional for code/fixture/pattern pitfalls):
      - ❌ **Bad:** Anti-pattern that caused friction.
      - ✅ **Good:** Robust, verified solution pattern.
- [ ] **Counter & Ineffective Learning Detection Engine:**
  - If a learning reaches $\ge 3$ occurrences and remains `ACTIVE`, mark status as `[ESCALATE]`.
  - `run_qa.py --preflight` and `manage-lessons-learned` report escalating items as high-priority tasks for guideline/compliance test graduation.
- [ ] **Comprehensive Skill Lifecycle Integration (Closed Loop):**
  - `init-session`: Displays active escalated and top-frequency lessons during agent onboarding.
  - `create-task`: Reminds agent of active *Task Creation* lessons (e.g. upfront module and test size preflights).
  - `review-task`: Checks *Task Review & Architecture Freeze* lessons during review.
  - `implement-task`: Prompts agent with relevant *Implementation & Verification* lessons before coding.
  - `query-task-history`: Indexes and searches `lessons_learned.md` when investigating past architectural rationale or bug patterns.
  - `create-guideline-rule`: Allows graduating a learning (`[GRADUATED -> <RULE-ID>]`) once formalized into a guideline rule.
- [ ] All new Python scripts and test modules strictly conform to $\le 400$ LOC (`CDE-PYT-018` / `CDE-TST-011`) and pass `poetry run python run_qa.py`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Schema & Data Contracts (`docs/engineering/lessons_learned.md`):**
  - Clean Markdown format parsed easily by standard regex and helper scripts:
    ```markdown
    ### LL-IMP-001: Central Resource Path Constant in Test Fixtures
    - **Status:** [ACTIVE] | **Occurrences:** 3 | **Last Seen:** TASK-161
    - **Tasks:** TASK-159, TASK-161, TASK-162
    - **Summary:** Tests calculating relative `.parents[N]` break when reorganized or nested.
    - **Actionable Rule:** Always import `SUPPORT_RESOURCES_DIR` from `tests.conftest` or `tests.functional.support.resources`.
    - **Examples:**
      - ❌ Bad:
        ```python
        sample_path = Path(__file__).parent.parent.parent / "resources" / "test.png"
        ```
      - ✅ Good:
        ```python
        from tests.conftest import SUPPORT_RESOURCES_DIR
        sample_path = SUPPORT_RESOURCES_DIR / "test.png"
        ```
    ```
- **Generator & Formatter Design (`.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py`):**
  - Extracts Section IV Markdown from `TaskEfficiencyReport`.
  - Cross-references `report.top_inspected_files` and `report.inspection_loops` against known signatures in `lessons_learned.md` to detect recurrences.
  - Formats clean Markdown sections $\le 50$ LOC for insertion into the task.
- **Finalize-Task Integration (`.agents/skills/finalize-task/scripts/finalize_task.py`):**
  - Uses `retrospective_formatter` to inject Section IV prior to moving the file to `archive/`.
  - Atomically runs `sync_lessons_learned(task_path, report)` to update counters.
- **Dedicated Skill & CLI (`manage-lessons-learned`):**
  - Script `.agents/skills/manage-lessons-learned/scripts/manage_lessons.py`:
    - `list [--active | --escalate | --all]`
    - `add --category <cat> --summary <sum> --rule <rule>`
    - `increment --id <id> --task <task_id>`
    - `graduate --id <id> --rule-id <rule_id>`
- **Target Files & Work Packages:**
  - **WP1: Task Template & Retrospective Formatter**
    - `docs/engineering/tasks/task_template.md` (MODIFY)
    - `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py` (NEW, $\le 180$ LOC)
    - `tests/scripts/test_retrospective_formatter.py` (NEW, $\le 120$ LOC)
  - **WP2: Lessons Learned Repository & Manager Engine**
    - `docs/engineering/lessons_learned.md` (NEW)
    - `.agents/skills/manage-lessons-learned/scripts/manage_lessons.py` (NEW, $\le 220$ LOC)
    - `tests/scripts/test_manage_lessons.py` (NEW, $\le 120$ LOC)
    - `.agents/skills/manage-lessons-learned/SKILL.md` (NEW)
  - **WP3: Finalize-Task Auto-Injection & Recurrence Detection**
    - `.agents/skills/finalize-task/scripts/finalize_task.py` (MODIFY, ~40 lines diff)
  - **WP4: Complete Skill Loop Integration & QA Gate**
    - Update skills: `init-session`, `create-task`, `review-task`, `implement-task`, `query-task-history`, `create-guideline-rule`.
    - Update `tests/compliance/document/test_tasks.py`.
    - Verification: `poetry run python run_qa.py`.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Script & Documentation Changes
- [ ] **Component: Task Retrospective & Lessons Learned Lifecycle**
  - [MODIFY] `docs/engineering/tasks/task_template.md`
  - [NEW] `.agents/skills/analyze-task-efficiency/scripts/retrospective_formatter.py`
  - [NEW] `docs/engineering/lessons_learned.md`
  - [NEW] `.agents/skills/manage-lessons-learned/scripts/manage_lessons.py`
  - [NEW] `.agents/skills/manage-lessons-learned/SKILL.md`
  - [MODIFY] `.agents/skills/finalize-task/scripts/finalize_task.py`
  - [MODIFY] `.agents/skills/init-session/SKILL.md`
  - [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [MODIFY] `.agents/skills/review-task/SKILL.md`
  - [MODIFY] `.agents/skills/implement-task/SKILL.md`
  - [MODIFY] `.agents/skills/query-task-history/SKILL.md`
  - [MODIFY] `.agents/skills/create-guideline-rule/SKILL.md`

#### Test Code Changes
- [ ] **Compliance & Script Tests**
  - [MODIFY] `tests/compliance/document/test_tasks.py`
  - [NEW] `tests/scripts/test_retrospective_formatter.py`
  - [NEW] `tests/scripts/test_manage_lessons.py`

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Targeted Tests:** `poetry run pytest tests/compliance/document/test_tasks.py tests/scripts/test_retrospective_formatter.py tests/scripts/test_manage_lessons.py`
- [ ] **Dry-Run Finalize:** Test Section IV injection and counter increment on a synthetic task.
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
