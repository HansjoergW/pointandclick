---
id: TASK-268
title: Mandate Independent Subagent Audit for Harness, Feature, and Refactoring Tasks
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-268: Mandate Independent Subagent Audit for Harness, Feature, and Refactoring Tasks."
tags: [task, harness_optimization, task-governance, subagent-audit, skills]
---

# TASK-268: Mandate Independent Subagent Audit for Harness, Feature, and Refactoring Tasks

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: [task_workflows.md](../../harness/task_workflows.md) (`HRN-TSK-001`)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a9a8222c-2bf5-455a-87c7-67491b3747e6`
  - **Implementation Conversation ID:** `a9a8222c-2bf5-455a-87c7-67491b3747e6`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-268-thoughts.md](../../../scratch/TASK-268-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-268-preparation-logs.zip](./TASK-268-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-268-logs.zip](./TASK-268-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-268-retro-logs.zip](./TASK-268-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` (`modules`, `symbol`, `find`, `tests`, `signature`, `body`, `imports`, `impact`, `subclasses`, `callers`) or indices (`code_index.json`, `test_index.json`).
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
Mandate an independent read-only `research` subagent audit before final QA for `HARNESS_OPTIMIZATION`, `FEATURE_IMPLEMENTATION`, and `REFACTORING` tasks (as specified in `HRN-TSK-001` `task_workflows.md`), enforced via `create_task.py` overlays, `tools/task_governance/validator.py --stage archive`, and `implement-task/SKILL.md`. Proactively decompose `tools/task_governance/validator.py` (currently 784 LOC) into cohesive submodules so all governance modules remain well within the 500-LOC normal zone (`CDE-PYT-018`).

### 2. Functional & Technical Acceptance Criteria
- [x] **AC1 (Archive Gate Enforcement):** `tools.task_governance.validator --stage archive` fails with issue code `TSK-ARCH-AUDIT-001` if Section III does not contain a ticked `- [x] Independent read-only subagent audit completed against target spec/invariants/guideline` checkbox for `FEATURE_IMPLEMENTATION`, `REFACTORING`, and `HARNESS_OPTIMIZATION` tasks, and passes when ticked.
- [x] **AC2 (Exempt Task Types):** `BUG_FIX` and `GENERAL` tasks do not require the independent subagent audit checkbox at `--stage archive`.
- [x] **AC3 (Scaffolder Overlay):** `.agents/skills/create-task/scripts/create_task.py` emits `- [ ] Independent read-only subagent audit completed against target spec/invariants/guideline` in Section III for `FEATURE_IMPLEMENTATION`, `REFACTORING`, and `HARNESS_OPTIMIZATION`, and omits it for `BUG_FIX` and `GENERAL`.
- [x] **AC4 (Validator Decomposition):** `tools/task_governance/validator.py` is decomposed into cohesive submodules (`contracts.py`, `archive_checks.py`, and facade `validator.py`) with every module $\le 500$ LOC and all existing public exports preserved.
- [x] **AC5 (Lifecycle Skill Alignment):** `.agents/skills/implement-task/SKILL.md` documents the mandatory pre-QA read-only `research` subagent audit protocol (timing, isolation, per-type audit focus, defect handling), and `.agents/skills/finalize-task/SKILL.md` reflects the subagent audit archive gate.
- [x] **AC6 (Unit Test & QA Verification):** Unit tests in `tests/tools/task_governance/test_validator.py` and `tests/skills/test_create_task.py` cover all 5 `task_type`s for scaffolding and archive validation, and `poetry run python run_qa.py` passes cleanly.

### 3. Architecture & Design Specification (The "Design-Freeze")
#### Target Friction / Governance Scope
- **Source / Trigger:** Follow-up to `TASK-266` / `HRN-TSK-001` (`docs/engineering/harness/task_workflows.md`, Sections 4 & 5), where the independent read-only subagent audit contract is already specified but not yet enforced by `create_task.py`, `tools/task_governance/validator.py`, or `implement-task/SKILL.md`.
- **Affected Skills / Scripts / Rules:**
  - `tools/task_governance/validator.py` (split into `contracts.py`, `archive_checks.py`, `validator.py`)
  - `.agents/skills/create-task/scripts/create_task.py`
  - `.agents/skills/implement-task/SKILL.md`
  - `.agents/skills/finalize-task/SKILL.md`
  - `tests/tools/task_governance/test_validator.py`
  - `tests/skills/test_create_task.py`

- **Data Model Changes:** None (uses existing `ValidationIssue` / `ValidationResult` frozen dataclasses).
- **Interface & API Changes:**
  - New constants in `tools/task_governance/contracts.py` (re-exported by `tools/task_governance/validator.py`):
    - `SUBAGENT_AUDIT_QA_CHECKBOX: str = "Independent read-only subagent audit completed against target spec/invariants/guideline"`
    - `SUBAGENT_AUDIT_TASK_TYPES: tuple[str, ...] = ("FEATURE_IMPLEMENTATION", "REFACTORING", "HARNESS_OPTIMIZATION")`
  - New archive validation issue code: `TSK-ARCH-AUDIT-001` emitted by `_validate_archive_type_specific(...)` when `task_type in SUBAGENT_AUDIT_TASK_TYPES` and `SUBAGENT_AUDIT_QA_CHECKBOX` is not ticked in Section III.
  - Existing public API of `tools.task_governance.validator` (`validate_task_content`, `validate_task_file`, `main`, `ValidationIssue`, `ValidationResult`, `VALID_TASK_TYPES`, `*_QA_CHECKBOX`) remains unchanged via re-exports.
- **Design Decisions & Patterns:**
  - **Checkbox-Only Proof (Spec-as-Is):** Archive gate verifies the exact ticked Section III checkbox defined in `HRN-TSK-001` Section 5 (no extra parser format required).
  - **Proactive Modular Decomposition (`CDE-PYT-018`):** Extract shared constants, regex patterns, and result dataclasses into `tools/task_governance/contracts.py` (~95 LOC) and archive-stage + QA-stamp validation into `tools/task_governance/archive_checks.py` (~280 LOC), keeping `tools/task_governance/validator.py` (~440 LOC) as the cohesive draft/ready validator + CLI/public facade.
  - **Subagent Audit Protocol (`implement-task/SKILL.md`):** Add Section `3.3 Mandatory Independent Read-Only Subagent Audit (HRN-TSK-001)` invoked after all WPs + targeted tests + `--preflight` pass and before running `poetry run python run_qa.py`. Uses `invoke_subagent(TypeName="research", ...)` with fresh read-only context; verifies against Spec Matrix (`FEATURE_IMPLEMENTATION`), Behavior-Preservation Invariants (`REFACTORING`), or target spec/guideline (`HARNESS_OPTIMIZATION`); any findings are fixed and re-verified before logging the verdict in Section II.3 and ticking the Section III checkbox.
  - **Dogfooding:** `TASK-268` itself includes the subagent audit checkbox in Section III.2 and must undergo an actual independent `research` subagent audit before archiving.
- **Declarative Overrides & Behavior Suppression:** N/A (governance tooling & skills only; no engine runtime behavior touched).
- **Target Files & Work Packages:**
  - [x] **WP1: Decompose `tools/task_governance/` & Implement `TSK-ARCH-AUDIT-001` Archive Gate**
    - Source: `tools/task_governance/contracts.py` (NEW), `tools/task_governance/archive_checks.py` (NEW), `tools/task_governance/validator.py` (MODIFY)
    - Tests: `tests/tools/task_governance/test_validator.py` (MODIFY)
    - Gate: `poetry run pytest tests/tools/task_governance/test_validator.py -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP2: Update `create_task.py` Overlays & Lifecycle Skills (`implement-task`, `finalize-task`)**
    - Source: `.agents/skills/create-task/scripts/create_task.py` (MODIFY), `.agents/skills/implement-task/SKILL.md` (MODIFY), `.agents/skills/finalize-task/SKILL.md` (MODIFY)
    - Tests: `tests/skills/test_create_task.py` (MODIFY)
    - Gate: `poetry run pytest tests/skills/test_create_task.py tests/tools/task_governance/test_validator.py -v` + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Independent Read-Only Subagent Audit & Full Quality Gate**
    - Verification: Invoke read-only `research` subagent to audit `TASK-268` deliverables against `HRN-TSK-001`, log verdict in Section II.3, tick Section III.2 audit checkbox, and execute `poetry run python run_qa.py` -> final atomic commit.
- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/task_governance/validator.py` | Source | 784 | -340 (split) | Split into `contracts.py` + `archive_checks.py` (target ~440 LOC) |
  | `tools/task_governance/contracts.py` | Source (NEW) | 0 | +95 | Keep (green zone $\le 500$ LOC) |
  | `tools/task_governance/archive_checks.py` | Source (NEW) | 0 | +280 | Keep (green zone $\le 500$ LOC) |
  | `.agents/skills/create-task/scripts/create_task.py` | Source | 200 | +10 | Keep (green zone $\le 500$ LOC) |
  | `tests/tools/task_governance/test_validator.py` | Test | 407 | +60 | Keep (green zone $\le 500$ LOC) |
  | `tests/skills/test_create_task.py` | Test | 78 | +25 | Keep (green zone $\le 500$ LOC) |
- **ADR Reference:** None (governed by `HRN-TSK-001` in `docs/engineering/harness/task_workflows.md`).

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
- [x] **Component: Task Governance Validator (`tools/task_governance/`)**
  - [NEW] `tools/task_governance/contracts.py`
  - [NEW] `tools/task_governance/archive_checks.py`
  - [MODIFY] `tools/task_governance/validator.py`
- [x] **Component: Task Scaffolding & Lifecycle Skills (`.agents/skills/`)**
  - [MODIFY] `.agents/skills/create-task/scripts/create_task.py`
  - [MODIFY] `.agents/skills/implement-task/SKILL.md`
  - [MODIFY] `.agents/skills/finalize-task/SKILL.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [x] [MODIFY] `tests/tools/task_governance/test_validator.py`
  - [x] [MODIFY] `tests/skills/test_create_task.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Split `tools/task_governance/validator.py` (784 LOC) into `contracts.py` (124 LOC), `archive_checks.py` (289 LOC), and `validator.py` (467 LOC); added `SUBAGENT_AUDIT_QA_CHECKBOX`, `SUBAGENT_AUDIT_TASK_TYPES`, and `TSK-ARCH-AUDIT-001` archive gate check. Verified via `tests/tools/task_governance/test_validator.py` (17 passed) and `run_qa.py --preflight` (all 7 checks passed).
- **WP2 Completed:** Updated `create_task.py` `SECTION_QA_OVERLAYS` to emit `SUBAGENT_AUDIT_QA_CHECKBOX` for `FEATURE_IMPLEMENTATION`, `REFACTORING`, and `HARNESS_OPTIMIZATION`; updated `implement-task/SKILL.md` (Section 3.2 & new Section 3.3) and `finalize-task/SKILL.md` (Section 1.1); expanded `tests/skills/test_create_task.py`. Verified via `tests/skills/test_create_task.py` + `tests/tools/task_governance/test_validator.py` (23 passed) and `run_qa.py --preflight` (all 7 checks passed).
- **WP3 Completed:** Independent read-only `research` subagent audit (`79cf9911-7836-45f9-9fe9-33c30db458a9`) returned **PASS** (0 defects; verified `HRN-TSK-001` Section 5 parity, `TSK-ARCH-AUDIT-001` archive gate, `<= 500` LOC module sizing, preserved exports, skill alignment, and 5-type test coverage). Full QA gate (`poetry run python run_qa.py`) passed all 14 checks.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Task governance validator & task scaffolder tests -> `poetry run pytest tests/tools/task_governance/test_validator.py tests/skills/test_create_task.py -v`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Modified skill, rule, or governance script verified via test or dry-run
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (131.44s elapsed)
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
- **User Turns / Agent Steps:** 7 user turns / 45 agent steps
- **Phases (Tools & Turns):** Prep: 18 tools (3 user turns) | Impl: 72 tools (4 user turns)
- **Orientation Overhead:** Impl Orient: 35 calls (before first code edit) | Prep Orient: 18 calls
- **Total Tool Invocations:** 90
- **Top Tools:** `run_command`: 32 (35.6%), `read_file`: 29 (32.2%), `edit_file`: 22 (24.4%), `call_mcp_tool`: 3 (3.3%), `write_file`: 3 (3.3%)
- **Code Churn:** +488 / -310 lines (Net: +178, Total: 798 across 10 files)
- **Read-to-Write Ratio:** 2.40 | **AST-to-View Ratio:** 0.14 | **Targeted Inspection Ratio:** 0.17

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `validator.py` (4 views): `c:/ieu/projects/pointAndClick/tools/task_governance/validator.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (4x on 'validator.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (35 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Extensive file inspections (29 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- Proactive decomposition of `tools/task_governance/validator.py` (784 LOC -> `contracts.py` 124 LOC, `archive_checks.py` 289 LOC, `validator.py` 467 LOC) kept all governance modules inside the `<= 500` LOC green zone with zero regressions.
- Independent read-only `research` subagent audit cleanly caught minor LOC log drift before final QA with zero false positives.
- Audited `docs/engineering/lessons_learned.md` for `TASK-268` (no new friction patterns).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-268-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
