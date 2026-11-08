---
id: TASK-242
title: remove-legacy-script-forwarding-shims-in-favor-of-direct-tools-invocations
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-242: Remove legacy script forwarding shims in scripts/ in favor of canonical direct invocations via tools packages."
tags: [task, harness_optimization, tooling, refactoring, cleanup]
---

# TASK-242: Remove Legacy Script Forwarding Shims in Favor of Direct Tools Invocations

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `cc92e7b9-aa37-4a30-a037-3c53a8b9a581`
  - **Implementation Conversation ID:** `None`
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
In accordance with our core guideline (🚫 *No Backwards Compatibility / Legacy Shims: Cleanly replace or delete old structures*), this task removes all forwarding shims in `scripts/`, equips the `tools/` packages with standard executable module entry points (`__main__.py` where appropriate or direct module execution via `python -m tools.<pkg>.<mod>`), and updates all call sites, skills, and compliance tests across the workspace.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Delete Forwarding Shims:** The following forwarding shim scripts are completely deleted from `scripts/`:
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
  - Verify each capability is directly and canonically executable via `poetry run python -m tools.<pkg>.<submodule>` or `poetry run python -m tools.<pkg>`:
    - Indexing: `poetry run python -m tools.indexing.code_index`, `tools.indexing.test_index`, `tools.indexing.module_map`
    - Arch Graph: `poetry run python -m tools.arch_graph.interactive_graph`, `tools.arch_graph.dependency_graph`
    - Spec Governance: `poetry run python -m tools.spec_governance.drift`, `tools.spec_governance.overview`, `tools.spec_governance.hasher`
    - Task Efficiency: `poetry run python -m tools.task_efficiency.dashboard`, `tools.task_efficiency.cli`
- [ ] **Synchronize Call Sites & Documentation:**
  - Update all invocation instructions in `.agents/skills/init-session/SKILL.md` to reference canonical module executions.
  - Update failure instructions and messages in compliance tests:
    - `tests/compliance/architecture/test_code_index_sync.py`
    - `tests/compliance/architecture/test_module_map_sync.py`
    - `tests/compliance/code/test_test_index_sync.py`
  - Update `inspect-ast` skill (`inspect_ast.py`) error messages instructing the user on how to regenerate `module_map.md`.
  - Update developer tools documentation (`docs/product/architecture/tools.md`) to reflect direct `python -m tools.*` usage.
- [ ] **Preserve Non-Shim Scripts:** True standalone asset utilities (`build_player_spritesheet.py`, `crop_backgrounds_to_16_9.py`, `apply_spritesheet_transparency.py`, `compile_story.py`, etc.) and the Antigravity hook `loop_detector.py` remain in `scripts/`.
- [ ] **Full QA Pass:** `poetry run python run_qa.py` passes completely with 0 errors or warnings.

---

### 3. Architecture & Design Specification (Target Packages & Work Packages)

The work is organized into 3 sequential Work Packages:

#### WP1: Canonical Module CLI Verification & __main__.py Provisioning
- Verify that every target tool module contains a `main()` block and executes properly under `poetry run python -m tools.<package>.<module>`.
- Add package-level `__main__.py` files where helpful (e.g. `tools/indexing/__main__.py` running all three index synchronizers by default).

#### WP2: Remove Forwarding Shims & Update Call Sites
- Delete the 9 identified forwarding shims in `scripts/`.
- Update references in:
  - `.agents/skills/init-session/SKILL.md`
  - `.agents/skills/inspect-ast/scripts/lib/module_mapper.py`
  - `tests/compliance/architecture/test_code_index_sync.py`
  - `tests/compliance/architecture/test_module_map_sync.py`
  - `tests/compliance/code/test_test_index_sync.py`
  - `docs/product/architecture/tools.md`

#### WP3: Quality Gate Verification & Index Synchronization
- Re-run indices and verify that `test_index.json`, `code_index.json`, and `module_map.md` reflect the deleted scripts without regressions.
- Execute full 14-stage QA gate (`poetry run python run_qa.py`).

---

### 4. Module Size Pre-Flight Check (CDE-PYT-018 / CDE-TST-011)

| Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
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
| `tools/indexing/__main__.py` | Source | NEW | ~30 | Create (Standard $\le 500$) |
| `tests/compliance/architecture/test_code_index_sync.py` | Test | 33 | ~5 | Modify (Standard $\le 500$) |
| `tests/compliance/architecture/test_module_map_sync.py` | Test | 33 | ~5 | Modify (Standard $\le 500$) |
| `tests/compliance/code/test_test_index_sync.py` | Test | 33 | ~5 | Modify (Standard $\le 500$) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Scripts Cleanup**
  - [DELETE] `scripts/update_code_index.py`
  - [DELETE] `scripts/update_test_index.py`
  - [DELETE] `scripts/update_module_map.py`
  - [DELETE] `scripts/generate_dependency_graph.py`
  - [DELETE] `scripts/generate_interactive_graph.py`
  - [DELETE] `scripts/spec_hash.py`
  - [DELETE] `scripts/generate_spec_overview.py`
  - [DELETE] `scripts/check_spec_drift.py`
  - [DELETE] `scripts/generate_efficiency_dashboard.py`
- [ ] **Component: Tools Package Entrypoints**
  - [NEW] `tools/indexing/__main__.py`

#### Test Code Changes
- [ ] **Compliance & Skills Tests**
  - [MODIFY] `tests/compliance/architecture/test_code_index_sync.py`
  - [MODIFY] `tests/compliance/architecture/test_module_map_sync.py`
  - [MODIFY] `tests/compliance/code/test_test_index_sync.py`

### 3. Execution Log / Notes
To be populated during execution.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Pre-flight Static Check:** `poetry run python run_qa.py --preflight`
- [ ] **Full QA Verification:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
# To be copied after successful run
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** [Turns / Tool Calls]
- **Tool Distribution:** [Tool Percentages]
- **Code Churn:** [Lines added/deleted/net]

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-242-logs.zip`.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive.

