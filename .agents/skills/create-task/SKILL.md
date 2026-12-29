---
name: create-task
description: Use this skill when you need to initialize a new task in the doc/engineering/tasks/planned/ directory. This skill ensures the task follows the standardized task_template.md with Section I (WHAT), Section II (HOW), and Section III (QA) plus log archiving metadata. Use this skill whenever a user mentions "create a task", "plan a task", or "start a work item".
---

# Create Task Skill

This skill automates the creation of tasks inside `doc/engineering/tasks/planned/` to ensure task-driven development compliance.

## Naming Convention
Task files must be named using the schema: `TASK-[ID]-[slug].md`, where `[ID]` is a sequential 3-digit number (e.g. `002`), and `[slug]` is a lowercase, hyphenated description (e.g. `refund-command`).

## Deterministic Task Scaffolding (Mandatory — `HRN-TSK-001`)
Do NOT manually copy `task_template.md` when creating a task. Always invoke the deterministic scaffolder from the repository root so the shared base template + type-specific overlay (`docs/engineering/harness/task_workflows.md`) are composed verbatim and validated against `--stage draft`:

```powershell
poetry run python .agents/skills/create-task/scripts/create_task.py --type <TASK_TYPE> --title "<Title>" --conversation-id <ID>
```

Allowed `<TASK_TYPE>` values:
- `FEATURE_IMPLEMENTATION`: Product functionality defined via Specification documents under `docs/product/specs/` (**Spec-First mandatory** at review).
- `BUG_FIX`: Correcting unintended defects or regressions (`WP1` = failing reproduction test).
- `REFACTORING`: Purely structural enhancement without changing observable behavior.
- `HARNESS_OPTIMIZATION`: Developer tooling, agent skills, prompt constitutions (`AGENTS.md`), compliance rules, or QA/governance scripts.
- `GENERAL`: Untyped work items that do not fit the 4 specialized categories (e.g., ad-hoc chores, standalone docs).

## Modes: Lightweight Draft vs. Full Elaboration
When a user asks to create a task (e.g. "erstell mal einen task dafür", "create a task for X"):
1. **Immediate Draft Creation (Reminder Mode):**
   - By default or when creating quick tasks/reminders, create the task file with `status: planned` (or `status: draft`).
   - Populate Title, ID, Metadata (including `Preparation Conversation ID` from the current session), and Section I.1 (Goal) with the rough idea and high-level context.
   - Leave detailed architecture, acceptance criteria, and work packages as structured placeholders.
   - **Interactive Prompt:** Prompt the user immediately after creating the draft:
     > "Draft task `TASK-XXX-[slug]` created in `docs/engineering/tasks/planned/`. Would you like to elaborate the full technical design and work packages now, or keep it as a reminder for later?"
2. **Detailed Elaboration (When Confirmed or Explicitly Requested):**
   - If the user confirms or asks for full planning upfront, proceed with full Section I.2 (Acceptance Criteria), Section I.3 (Design-Freeze, Work Packages, Pre-Flight Module Size Check, and Bi-Directional Test Path Mirroring).
   - **Passive Spec Drift Audit:** Run `poetry run python -m tools.ase_compliance check --stage qa --rule DOC-SPC-002 --format json`. If any drift is reported between specification hashes and test markers:
     - Prompt the user via `ask_question` asking whether adapting and aligning these drifted test markers should be included in the scope of the current task.
     - If approved, incorporate the affected test files into the task Work Packages and Acceptance Criteria.

## Fields to Populate on Creation
When creating a new task from the template below, fill in the following fields immediately (all task text, descriptions, and criteria must be written strictly in **English**):
- **Language Directive:** The planning dialogue with the user and the task content must be in **English**, regardless of whether the user prompts in German or English.
- **Status:** Set to `PLANNED` (or `DRAFT`).
- **Task Type:** Set to the correct type based on the Work Item (`DOC-TSK-002` / `HRN-TSK-001`):
  - `FEATURE_IMPLEMENTATION`: New user-facing gameplay features, narrative systems, or engine capabilities (Spec-First).
  - `REFACTORING`: Structural enhancement of engine architecture and domain logic (EventBus, Coordinators, Submodules).
  - `BUG_FIX`: Correcting unintended defects or regressions.
  - `HARNESS_OPTIMIZATION`: Developer tooling, agent skills, prompt constitutions (`AGENTS.md`), compact QA tooling, or code/test/doc compliance rules designed for agent efficiency and anti-hallucination (even when broad `src/` sweeps are involved).
  - `GENERAL`: Untyped work items that do not fit the 4 specialized categories.
- **Requirement / Bug Report Reference:** Link to the relevant source document if available.
- **Active Guidelines:** Link to `doc/engineering/guidelines/` (must always be populated).
- **Preparation Conversation ID:** Insert the current session's Conversation ID. Set Implementation and Retrospective IDs to `None`.
- **Goal (Section I.1):** Fill in the goal based on the user's input or the Work Item.
- **Scope Evaluation & Work Packages (Section I.3 WP Heuristic):**
  - Evaluate the breadth of the planned task: If touching multiple architectural layers (e.g. `core` + `presentation` + `cli`) or creating/modifying more than 2–3 modules, structure Section I.3 with sequential Work Packages (`WP1`, `WP2`, `WP3`, ...).
  - Explicitly enumerate concrete target file paths for both source files and test files under each WP (e.g. `WP1: ... - Source: ... - Tests: ...`), consulting `docs/product/architecture/code_index.json` and `test_index.json`.
  - **Mandatory Standalone Final QA Work Package:** Every multi-WP task MUST end with a dedicated standalone final WP (`Compliance, Independent Audit & Full Quality Gate`) executing `poetry run python run_qa.py` and the independent read-only subagent audit -> final atomic commit. Never bundle the monolithic full QA gate into a code, unit-test, or E2E authoring WP (those use targeted pytest + `--preflight`).
- **Mandatory Bug Reproduction & Regression Test Work Package for BUG_FIX Tasks (DOC-TSK-005):**
  - If `task_type` is `BUG_FIX`, **WP1 must always be dedicated to authoring or updating tests that reproduce the reported bug(s)** before any source implementation fixes are scheduled.
  - Follow the test hierarchy:
    1. *Unit Test (Preferred)*: Targeted, fast test under `tests/functional/unit/` (mirroring the source module) or `demo_game/tests/unit/`.
    2. *Integration Test*: Cross-subsystem interaction test under `tests/functional/` or `demo_game/tests/`.
    3. *E2E Test*: Visual workflow or state transitions in `tests/functional/e2e/pacdesigner/` or gameplay scenario.
  - Structure subsequent work packages (`WP2`, `WP3`, ...) for the actual code fix and verification.
- **Mandatory Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  - Before finalizing Section I.3, check and record the existing line count of every file planned to be modified—**explicitly including all target test files under `tests/` and `demo_game/tests/`**, not just source files under `src/`.
  - Populate the `Module Size Pre-Flight Check` markdown table in Section I.3 with exact current line counts and estimated additions.
  - Tiered thresholds: $\le 500$ LOC (normal green zone), $500$–$800$ LOC (soft advisory zone), $> 800$ LOC (hard failure ceiling) for both source files (`CDE-PYT-018`) and test files (`CDE-TST-011`).
  - **Proactive Decomposition Rule:** If any target module or test file already reaches $\ge 500$ LOC, or planned functionality/test cases are likely to push the file beyond $600$–$700$ LOC, evaluate whether the module remains single-responsibility or must be decomposed upfront into dedicated submodules or dedicated scenario test files across the Work Packages.
- **Mandatory Bi-Directional Unit Test Path Mirroring (CDE-TST-001 & CDE-TST-002, LL-REV-003):**
  - When enumerating target test files in Section I.3 and the Pre-Flight Check table, every planned unit test under `tests/functional/unit/` **must strictly mirror** the target module's package path in `src/` (e.g. `src/pacdesigner/canvas/items/gizmos/movement/patrol_gizmo.py` $\leftrightarrow$ `tests/functional/unit/pacdesigner/canvas/items/gizmos/movement/test_patrol_gizmo.py`).
  - Never place test files directly into `tests/functional/<package>/` (e.g. `tests/functional/pacdesigner/test_patrol_gizmo.py`), as this breaks `test_functional_subdirectories_whitelist` and `test_unit_tests_mirror_source_structure`.
- **E2E Test, Use Case & `e2e_coverage.yaml` Completeness Check (`DOC-SPC-006`):**
  - For `FEATURE_IMPLEMENTATION` (and user-facing `BUG_FIX`) tasks touching `FW-*` or `DSN-*` specs, run `poetry run python -m tools.ase_compliance e2e-coverage --context <fw|dsn> --only-uncovered` during detailed elaboration.
  - Explicitly plan required E2E test additions/adaptations (`tests/functional/e2e/`), Use Case description updates (`docs/product/usecases/<context>/UC-*.md`), and hash-verified `e2e_coverage.yaml` entries in a dedicated WP before the standalone final QA WP, and include affected E2E test files in the `Module Size Pre-Flight Check` table.
- **User Documentation Sync Check (`docs/user/`):**
  - For `FEATURE_IMPLEMENTATION` (and user-facing `BUG_FIX`) tasks adding or changing features, constraints, CLI commands, validators, or Scene Designer behaviors, inspect `docs/user/` (`framework/`, `designer/`, `gamedev/`) during elaboration and explicitly list affected user guide files in the Work Packages (or record `N/A — internal only` when no user-facing surface changes).
- **PySide6 C++ Binding Method Whitelisting Check (P-CDE-PYT-007, LL-IMP-014):**
  - If the task creates or modifies Qt visual or layout logic using native C++ methods that do not accept Python keyword arguments (e.g. `QPainterPath.moveTo/lineTo`, `QGraphicsItemGroup.removeFromGroup`, `QBoxLayout.takeAt/removeWidget`, `QPainter.drawText`), verify whether they are listed in `pyproject.toml` under `[tool.compliance.keyword_only_calls]` `pyside6_qt`. If missing, plan the whitelist addition as part of the task design.
- **UI Method Decomposition Check (CDE-PYT-021):**
  - If the task creates or modifies UI / Qt components (such as canvas redraws, item renderers, or inspectors in `pacdesigner`), the design in Section I.3 must explicitly specify decomposed private helper methods per visual layer/concern (e.g. `_load_background_layer()`, `_update_walkbox_item()`) rather than accumulating logic in monolithic update routines, preventing Ruff complexity violations (`PLR0912`, `PLR0915`).
- **PySide6 Signal Lifecycle & Handle Stability Check (CDE-QT6):**
  - If the task creates or modifies `pacdesigner` inspectors or interactive canvas items, verify compliance with `docs/engineering/guidelines/code/python_pyside6_guideline.md` (`P-CDE-QT6-001`, `P-CDE-QT6-002`, `P-CDE-QT6-003`) and ensure tests verify signal blocking, stable coordinates, and in-place updates.
- **Consult Task Creation Lessons Learned:**
  - Check `docs/engineering/lessons_learned.md` Section 1 (*Task Creation & Scoping*, e.g. `LL-TSK-001`, `LL-REV-003`) to ensure common planning omissions are avoided.

Leave all other sections (HOW, QA, Retrospective, Archiving) as template placeholders.

## Task Template (Single Source of Truth)

> [!IMPORTANT]
> Do NOT manually copy `task_template.md` or use an embedded/remembered copy. Always invoke
> `.agents/skills/create-task/scripts/create_task.py`, which reads
> [`docs/engineering/tasks/task_template.md`](../../../docs/engineering/tasks/task_template.md)
> as the shared base template, injects the exact `HRN-TSK-001` type-specific overlay, and
> validates the generated file against `--stage draft`.

Rationale: deterministic scaffolding prevents template drift and guarantees all Common Invariants and type-specific blocks are present from creation.
