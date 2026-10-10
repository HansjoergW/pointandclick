---
id: TASK-179
title: enforce-upfront-test-module-size-checks-and-graduate-ll-tsk-001
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-179: Enforce upfront test module size checks in task template and skills, and graduate LL-TSK-001."
tags: [task, harness_optimization, module_size, lessons_learned, compliance]
---

# TASK-179: Enforce Upfront Test Module Size Checks and Graduate LL-TSK-001

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Guideline: [test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md) (Rule `CDE-TST-011`)
  - Guideline: [python_coding_guideline.md](../../../engineering/guidelines/code/python_coding_guideline.md) (Rule `CDE-PYT-018`)
  - Lessons Learned: [lessons_learned.md](../../../engineering/lessons_learned.md) (`LL-TSK-001`)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `66861af3-9de2-4140-aced-f1123bcb10a9`
  - **Design & Thought Log:** [TASK-179-thoughts.md](../../../scratch/TASK-179-thoughts.md)
  - **Execution Logs Archive:** [TASK-179-logs.zip](./TASK-179-logs.zip)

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
Address recurrent friction identified in `LL-TSK-001` (4 occurrences across tasks) where agents repeatedly inspect `src/` file sizes during planning but fail to check existing test file line counts, leading to late QA gate failures under `CDE-TST-011` (>400 LOC). Update the canonical task template (`task_template.md`), enhance task creation and review skills (`create-task`, `review-task`), strengthen compliance verification if needed, and graduate `LL-TSK-001` in `lessons_learned.md`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Canonical task template (`docs/engineering/tasks/task_template.md`) explicitly contains a dedicated `Module Size Pre-Flight Check` sub-section in Section I.3 with mandatory fields for both source and test files (`File`, `Current LOC`, `Decomposition Needed`).
- [ ] `.agents/skills/create-task/SKILL.md` explicitly instructs agents to populate the `Module Size Pre-Flight Check` table/block for target test files alongside source files.
- [ ] `.agents/skills/review-task/SKILL.md` explicitly mandates rejecting or returning any task whose Section I.3 targets test files with $\ge 200$ LOC without an upfront test decomposition plan.
- [ ] `LL-TSK-001` in `docs/engineering/lessons_learned.md` is updated to `[GRADUATED]` with references to TASK-179 and the updated template/skills.
- [ ] All compliance and QA checks pass (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Template Enhancement (`docs/engineering/tasks/task_template.md`):**
  Add an explicit, standardized checklist sub-block in Section I.3 under Target Files:
  ```markdown
  #### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/...` | Source | ... | ... | Keep / Split |
  | `tests/...` | Test | ... | ... | Keep / Split |
  ```
- **Skill Updates:**
  - In `create-task/SKILL.md`, clarify that test files in `tests/` and `demo_game/tests/` must have their current line counts measured and recorded in the pre-flight table before task approval.
  - In `review-task/SKILL.md`, enforce that any task targeting an existing test file with $\ge 200$ LOC must demonstrate how new test cases will not push the module past $250$–$300$ LOC, or define dedicated scenario test submodules upfront.
- **Target Files & Work Packages:**
  - **WP1: Task Template & Skill Specifications**
    - Target: `docs/engineering/tasks/task_template.md` (Current LOC: 155)
    - Target: `.agents/skills/create-task/SKILL.md` (Current LOC: 50)
    - Target: `.agents/skills/review-task/SKILL.md` (Current LOC: 64)
  - **WP2: Lessons Learned Graduation**
    - Target: `docs/engineering/lessons_learned.md` (Current LOC: 196)
  - **WP3: Quality Gate & Compliance Verification**
    - Verification: `poetry run python run_qa.py`

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `docs/engineering/tasks/task_template.md` | Doc/Template | 155 | +10 | Keep (Well under threshold) |
| `.agents/skills/create-task/SKILL.md` | Skill Doc | 50 | +10 | Keep (Well under threshold) |
| `.agents/skills/review-task/SKILL.md` | Skill Doc | 64 | +10 | Keep (Well under threshold) |
| `docs/engineering/lessons_learned.md` | Lessons Doc | 196 | +5 | Keep (Registry document) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines).

### 2. Implementation Checklist & Files Changed

#### Documentation & Skills Changes
- [x] **Templates & Skills**
  - [MODIFY] [task_template.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/tasks/task_template.md)
  - [MODIFY] [create-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/create-task/SKILL.md)
  - [MODIFY] [review-task/SKILL.md](file:///c:/ieu/projects/pointAndClick/.agents/skills/review-task/SKILL.md)
- [x] **Lessons Learned**
  - [MODIFY] [lessons_learned.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/lessons_learned.md)

### 3. Execution Log / Notes
- Updated `task_template.md` Section I.3 to embed the mandatory `Module Size Pre-Flight Check` table for both source and test files.
- Updated `create-task/SKILL.md` to instruct agents to measure and record line counts of target test files under `tests/` and `demo_game/tests/` into the pre-flight table.
- Updated `review-task/SKILL.md` Step 6 to mandate verifying the presence of the pre-flight check table and enforcing the rejection/return of tasks adding tests to files approaching $\ge 200$ LOC without an upfront test split.
- Updated `lessons_learned.md` graduating `LL-TSK-001` to `[GRADUATED]`, referencing TASK-179 and updated guidelines/skills.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/` (All passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py --preflight` (Passed, 19.77s)
- [x] **Full QA Suite:** `poetry run python run_qa.py` (Passed, 104.16s)

### 2. Compliance Check
- [x] Guideline rules `CDE-PYT-018` and `CDE-TST-011` remain strictly adhered to.
- [x] Frontmatter compliance passes for all task and guideline files.

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (104.16s elapsed)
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

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 6 user turns / 95 agent steps
- **Phases (Tools & Turns):** Prep: 18 tools (2 user turns) | Impl: 64 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 64 calls (before first code edit) | Prep Orient: 18 calls
- **Total Tool Invocations:** 82
- **Top Tools:** `view_file`: 29 (35.4%), `run_command`: 24 (29.3%), `replace_file_content`: 11 (13.4%), `schedule`: 6 (7.3%), `list_dir`: 4 (4.9%)
- **Code Churn:** +202 / -120 lines (Net: +82, Total: 322 across 6 files)
- **Read-to-Write Ratio:** 5.40 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-179-enforce-upfront-test-module-size-checks-and-graduate-ll-tsk-001.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-179-enforce-upfront-test-module-size-checks-and-graduate-ll-tsk-001.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'TASK-179-enforce-upfront-test-module-size-checks-and-graduate-ll-tsk-001.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (64 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json' or 'test_index.json' to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Extensive file inspections (29 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Upfront Pre-Flight Table Enforcement:** Embedding concrete markdown tables in canonical task templates (`task_template.md`) ensures that agents systematically check, measure, and record line counts of existing test modules before task review approval, avoiding late QA gate surprises under `CDE-TST-011`.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-179-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
