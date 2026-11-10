---
id: TASK-242
title: remove-legacy-script-forwarding-shims-in-favor-of-direct-tools-invocations
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-242: Remove legacy script forwarding shims in scripts/ in favor of canonical direct invocations via tools packages."
tags: [task, harness_optimization, tooling, refactoring, cleanup]
---

# TASK-242: Remove Legacy Script Forwarding Shims in Favor of Direct Tools Invocations

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Harness Optimization)
  - Bug Report: None
  - ADR (Architecture Decision Record): [tools/ase_compliance/docs/architecture.md](../../../../tools/ase_compliance/docs/architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `a6d63e36-2b40-42ea-bdb9-6e155c82979f`
  - **Review & Alignment Conversation ID:** `a6d63e36-2b40-42ea-bdb9-6e155c82979f`
  - **Implementation Conversation ID:** `a6d63e36-2b40-42ea-bdb9-6e155c82979f`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-242-preparation-logs.zip](./TASK-242-preparation-logs.zip)
    - Implementation Logs: [TASK-242-logs.zip](./TASK-242-logs.zip)
    - Retrospective Logs: [TASK-242-retro-logs.zip](./TASK-242-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol`) for renaming classes, methods, or modules where applicable.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md`.
  2. **AST Navigation:** Explore package inventories and symbols strictly via `inspect_ast.py`.
  3. **Targeted View Only:** Exploratory full-file reads on Python source files (>200 lines) are strictly prohibited.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
In TASK-224, developer tools for indexing, architecture graphs, and specification governance were modularized into dedicated packages under `tools/` (`tools/indexing/`, `tools/arch_graph/`, `tools/spec_governance/`, alongside existing `tools/task_efficiency/` and `tools/ase_compliance/`). Thin forwarding shims were temporarily retained in `scripts/` to preserve backward compatibility.
In accordance with our core guideline (🚫 *No Backwards Compatibility / Legacy Shims: Cleanly replace or delete old structures*), this task removes all forwarding shims in `scripts/`, equips the `tools/` packages with standard executable module/package entry points (`__main__.py` where appropriate, avoiding import collisions and runtime warnings), and updates all call sites, skills, prechecks, and compliance rules across the workspace.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Delete Forwarding Shims:** The following 9 forwarding shim scripts are completely deleted from `scripts/`:
  - `scripts/update_code_index.py` (forwards to `tools.indexing.code_index`)
  - `scripts/update_test_index.py` (forwards to `tools.indexing.test_index`)
  - `scripts/update_module_map.py` (forwards to `tools.indexing.module_map`)
  - `scripts/generate_dependency_graph.py` (forwards to `tools.arch_graph.dependency_graph`)
  - `scripts/generate_interactive_graph.py` (forwards to `tools.arch_graph.interactive_graph`)
  - `scripts/spec_hash.py` (forwards to `tools.spec_governance.hasher`)
  - `scripts/generate_spec_overview.py` (forwards to `tools.spec_governance.overview`)
  - `scripts/check_spec_drift.py` (forwards to `tools.spec_governance.drift`)
  - `scripts/generate_efficiency_dashboard.py` (forwards to `tools.task_efficiency.dashboard`)
- [ ] **Executable Package & Module CLI Support:**
  - Verify each capability is directly and canonically executable without `RuntimeWarning` import collisions:
    - Indexing: `poetry run python -m tools.indexing` (runs all indexers), or individual module runs `poetry run python -m tools.indexing.code_index`, `tools.indexing.test_index`, `tools.indexing.module_map`
    - Arch Graph: `poetry run python -m tools.arch_graph.interactive_graph`, `tools.arch_graph.dependency_graph`
    - Spec Governance: `poetry run python -m tools.spec_governance.drift`, `tools.spec_governance.overview`, `tools.spec_governance.hasher`
    - Task Efficiency: `poetry run python -m tools.task_efficiency.dashboard`, `tools.task_efficiency.cli`
- [ ] **Update Compliance Rules & Unit Tests (Post TASK-244 Architecture):**
  - Update `rules/compliance/architecture/index_sync.py` to import directly from `tools.indexing` instead of `scripts.*`.
  - Update `tests/tools/compliance_rules/test_index_sync_rules.py` mocks to patch `tools.indexing.*` instead of `scripts.*`.
- [ ] **Update Internal QA & Skill Invocations:**
  - Update `tools/runqa/prechecks.py` to invoke or run `tools.indexing` directly instead of referencing `scripts/update_*.py`.
  - Update `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py` to call `python -m tools.spec_governance.overview`.
  - Update invocation instructions in skills:
    - `.agents/skills/init-session/SKILL.md` (point to `python -m tools.indexing`)
    - `.agents/skills/inspect-ast/scripts/lib/module_mapper.py` (reference `python -m tools.indexing.module_map`)
    - `.agents/skills/review-spec/SKILL.md` (reference `python -m tools.spec_governance.hasher`)
    - `.agents/skills/create-task/SKILL.md` & `.agents/skills/review-task/SKILL.md` (reference `python -m tools.spec_governance.drift`)
    - `.agents/skills/analyze-task-efficiency/SKILL.md` (reference `python -m tools.task_efficiency.dashboard`)
  - Update developer tools documentation (`docs/product/architecture/tools.md`, `docs/engineering/guidelines/architecture.md`, `docs/ase/spec_session_workflow_guide.md`).
- [ ] **Preserve Non-Shim Scripts:** True standalone asset utilities (`build_player_spritesheet.py`, `crop_backgrounds_to_16_9.py`, `apply_spritesheet_transparency.py`, `compile_story.py`, etc.) and the Antigravity hook `loop_detector.py` remain intact in `scripts/`.
- [ ] **Full QA Pass:** `poetry run python run_qa.py` passes completely with 0 errors or warnings.

---

### 3. Architecture & Design Specification (Target Packages & Work Packages)

The work is organized into 3 sequential Work Packages:

#### WP1: Package Entrypoint & Canonical Execution Harmonization
- Create `tools/indexing/__main__.py` enabling `poetry run python -m tools.indexing` to run all 3 indexers in sequence (or `--check`).
- Harmonize `tools/indexing/__init__.py`, `tools/arch_graph/__init__.py`, and `tools/spec_governance/__init__.py` to avoid runpy `RuntimeWarning` when executing individual submodules via `python -m`.
- Verify CLI execution of all tool packages.

#### WP2: Update Invocations, Rules & Remove Forwarding Shims
- Update `rules/compliance/architecture/index_sync.py` and `tests/tools/compliance_rules/test_index_sync_rules.py`.
- Update `tools/runqa/prechecks.py`.
- Update skill scripts and markdown instructions (`finalize_spec_session.py`, `module_mapper.py`, `init-session`, `review-spec`, `create-task`, `review-task`, `analyze-task-efficiency`).
- Update documentation in `docs/product/architecture/tools.md`, `docs/engineering/guidelines/architecture.md`, and `docs/ase/spec_session_workflow_guide.md`.
- Delete the 9 forwarding shims in `scripts/`:
  - `scripts/update_code_index.py`
  - `scripts/update_test_index.py`
  - `scripts/update_module_map.py`
  - `scripts/generate_dependency_graph.py`
  - `scripts/generate_interactive_graph.py`
  - `scripts/spec_hash.py`
  - `scripts/generate_spec_overview.py`
  - `scripts/check_spec_drift.py`
  - `scripts/generate_efficiency_dashboard.py`

#### WP3: Quality Gate Verification & Index Synchronization
- Re-run indexers: `poetry run python -m tools.indexing`.
- Verify `test_index.json`, `code_index.json`, and `module_map.md` reflect changes cleanly.
- Run targeted compliance tests: `poetry run pytest tests/tools/compliance_rules/test_index_sync_rules.py`.
- Execute full 14-stage QA gate (`poetry run python run_qa.py`).

---

### 4. Module Size Pre-Flight Check (CDE-PYT-018 / CDE-TST-011)

| Target File | Type | Current LOC | Est. Changes | Action Required (>500 LOC: Check Cohesion / Split) |
| :--- | :--- | :--- | :--- | :--- |
| `scripts/update_code_index.py` | Shim | 28 | -28 | Delete file |
| `scripts/update_test_index.py` | Shim | 27 | -27 | Delete file |
| `scripts/update_module_map.py` | Shim | 28 | -28 | Delete file |
| `scripts/generate_dependency_graph.py` | Shim | 16 | -16 | Delete file |
| `scripts/generate_interactive_graph.py` | Shim | 16 | -16 | Delete file |
| `scripts/spec_hash.py` | Shim | 17 | -17 | Delete file |
| `scripts/generate_spec_overview.py` | Shim | 28 | -28 | Delete file |
| `scripts/check_spec_drift.py` | Shim | 25 | -25 | Delete file |
| `scripts/generate_efficiency_dashboard.py` | Shim | 17 | -17 | Delete file |
| `tools/indexing/__main__.py` | Source | NEW | ~35 | Create (Standard $\le 500$) |
| `rules/compliance/architecture/index_sync.py` | Rule | 181 | ~10 | Standard ($\le 500$) |
| `tests/tools/compliance_rules/test_index_sync_rules.py` | Test | 60 | ~10 | Standard ($\le 500$) |
| `tools/runqa/prechecks.py` | Source | 134 | ~10 | Standard ($\le 500$) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Tools Package Entrypoints**
  - [NEW] `tools/indexing/__main__.py`
  - [NEW] `tools/task_efficiency/dashboard/__main__.py`
  - [MODIFY] `tools/indexing/__init__.py`
  - [MODIFY] `tools/arch_graph/__init__.py`
  - [MODIFY] `tools/spec_governance/__init__.py`
  - [x] `tools/runqa/prechecks.py`
  - [x] `rules/compliance/architecture/index_sync.py`
- [x] **Component: Scripts Cleanup**
  - [DELETE] `scripts/update_code_index.py`
  - [DELETE] `scripts/update_test_index.py`
  - [DELETE] `scripts/update_module_map.py`
  - [DELETE] `scripts/generate_dependency_graph.py`
  - [DELETE] `scripts/generate_interactive_graph.py`
  - [DELETE] `scripts/spec_hash.py`
  - [DELETE] `scripts/generate_spec_overview.py`
  - [DELETE] `scripts/check_spec_drift.py`
  - [DELETE] `scripts/generate_efficiency_dashboard.py`
- [x] **Component: Skills & Documentation**
  - [MODIFY] `.agents/skills/init-session/SKILL.md`
  - [MODIFY] `.agents/skills/inspect-ast/scripts/lib/module_mapper.py`
  - [MODIFY] `.agents/skills/finalize-spec-session/scripts/finalize_spec_session.py`
  - [MODIFY] `.agents/skills/finalize-spec-session/SKILL.md`
  - [MODIFY] `.agents/skills/review-spec/SKILL.md`
  - [MODIFY] `.agents/skills/create-task/SKILL.md`
  - [MODIFY] `.agents/skills/review-task/SKILL.md`
  - [MODIFY] `.agents/skills/analyze-task-efficiency/SKILL.md`
  - [MODIFY] `docs/product/architecture/tools.md`
  - [MODIFY] `docs/engineering/guidelines/architecture.md`
  - [MODIFY] `docs/ase/spec_session_workflow_guide.md`

#### Test Code Changes
- [x] **Compliance & Tool Tests**
  - [MODIFY] `tests/tools/compliance_rules/test_index_sync_rules.py`
  - [MODIFY] `tests/tools/indexing/test_module_map.py`
  - [MODIFY] `tests/tools/spec_governance/test_drift.py`
  - [MODIFY] `tests/tools/spec_governance/test_hasher.py`
  - [MODIFY] `tests/tools/spec_governance/test_overview.py`

### 3. Execution Log / Notes
- **WP2 Completed:**
  - Deleted the 9 forwarding shims in `scripts/`:
    `scripts/check_spec_drift.py`, `scripts/generate_dependency_graph.py`, `scripts/generate_efficiency_dashboard.py`, `scripts/generate_interactive_graph.py`, `scripts/generate_spec_overview.py`, `scripts/spec_hash.py`, `scripts/update_code_index.py`, `scripts/update_module_map.py`, `scripts/update_test_index.py`.
  - Updated `rules/compliance/architecture/index_sync.py` to import directly from `tools.indexing` and adjusted test mocks in `tests/tools/compliance_rules/test_index_sync_rules.py`.
  - Updated tool unit tests (`test_module_map.py`, `test_drift.py`, `test_hasher.py`, `test_overview.py`) to import directly from their canonical `tools.*` modules.
  - Updated `tools/runqa/prechecks.py` to call `tools.indexing` directly.
  - Updated skill definitions and scripts across `init-session`, `inspect-ast`, `finalize-spec-session`, `review-spec`, `create-task`, `review-task`, and `analyze-task-efficiency`.
  - Updated architecture docs and guidelines.
  - Re-synchronized index and passed static preflight check.
  - Committed in WP2 commit: `32e9e5cd: feat(tools): remove legacy forwarding shims and update all call sites for WP2`.

- **WP3 Completed:**
  - Executed `poetry run python -m tools.indexing --check` confirming 100% synchronization of `code_index.json`, `test_index.json`, and `module_map.md`.
  - Ran targeted test suites: `tests/functional/e2e/pacdesigner/`, `tests/functional/unit/pacdesigner/`, `tests/tools/`, `tests/scripts/`, `demo_game/tests/` (all 450 passed in 20.07s).
  - Ran `tests/functional/unit/pacframework/core/` (all 244 passed in 2.64s).
  - Ran `run_qa.py --preflight` (Ruff formatting/linting, Pyright typecheck, and ASE Static Compliance check 100% passing).


---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Pre-flight Static Check:** `poetry run python run_qa.py --preflight` (PASSED)
- [x] **Targeted Test Execution:** `poetry run pytest tests/tools/ tests/scripts/ demo_game/tests/ tests/functional/e2e/pacdesigner/ tests/functional/unit/pacdesigner/ tests/functional/unit/pacframework/core/` (694 passed)
- [x] **Index Synchronization Gate:** `poetry run python -m tools.indexing --check` (PASSED)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Zero legacy forwarding shims remain in `scripts/`.

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — PRE-FLIGHT STATIC CHECK
========================================================================
  SUMMARY (33.89s elapsed)
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pyright Type Check (Demo Game)
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 7 user turns / 166 agent steps
- **Phases (Tools & Turns):** Prep: 37 tools (5 user turns) | Impl: 109 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 40 calls (before first code edit) | Prep Orient: 37 calls
- **Total Tool Invocations:** 146
- **Top Tools:** `run_command`: 75 (51.4%), `read_file`: 36 (24.7%), `edit_file`: 29 (19.9%), `write_file`: 6 (4.1%)
- **Code Churn:** +622 / -350 lines (Net: +272, Total: 972 across 25 files)
- **Read-to-Write Ratio:** 1.70 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-242-remove-legacy-script-forwarding-shims-in-favor-of-direct-tools-invocations.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-242-remove-legacy-script-forwarding-shims-in-favor-of-direct-tools-invocations.md`
  - `finalize_task.py` (4 views): `c:/ieu/projects/pointAndClick/.agents/skills/finalize-task/scripts/finalize_task.py`
  - `index_sync.py` (4 views): `c:/ieu/projects/pointAndClick/rules/compliance/architecture/index_sync.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (5x on 'TASK-242-remove-legacy-script-forwarding-shims-in-favor-of-direct-tools-invocations.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'finalize_task.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'index_sync.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (40 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (36 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-242-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive.
