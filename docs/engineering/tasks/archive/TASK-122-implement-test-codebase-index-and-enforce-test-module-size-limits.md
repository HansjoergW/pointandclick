---
id: TASK-122
title: Implement Test Codebase Index and Enforce Test Module Size Limits
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: Establish an automated test codebase index (docs/product/architecture/test_index.json) mapping test suites, cases, and compliance markers, and enforce test module size limits with rule CDE-TST-011.
tags: [task, test-index, compliance, test-structure, module-size, agentic-efficiency]
conversation_id: "b03fb9ca-0482-45a6-91ab-1b84eb0ef72d"
references:
  requirement: null
  bug_report: null
  adr: null
  guidelines: docs/engineering/guidelines/code/test_structure_guideline.md
---

# TASK-122: Implement Test Codebase Index and Enforce Test Module Size Limits

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement: null
  - Bug Report: null
  - ADR (Architecture Decision Record): null
  - Active Guidelines: [docs/engineering/guidelines/code/test_structure_guideline.md](../../../engineering/guidelines/code/test_structure_guideline.md)
  - Preceding Tasks:
    - [docs/engineering/tasks/archive/TASK-120-implement-codebase-index-module-size-limits-and-agentic-workflow-guardrails.md](../../../engineering/tasks/archive/TASK-120-implement-codebase-index-module-size-limits-and-agentic-workflow-guardrails.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `b03fb9ca-0482-45a6-91ab-1b84eb0ef72d`
  - **Design & Thought Log:** [TASK-122-thoughts.md](../../../scratch/TASK-122-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-122-logs.zip](./TASK-122-logs.zip) (Created during archiving)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production and test code must not use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects or test doubles.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods, functions, and dataclasses must enforce keyword-only arguments (`*`).
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md`.
- 🧪 **Test-First & QA Gate:** All changes must maintain >=90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Repeated file inspection of test modules by AI agents creates substantial token consumption and orientation latency across tasks. Furthermore, while production modules under `src/` are capped at 400 lines (rule `CDE-PYT-018`), test files have grown unchecked (e.g. `test_layers.py` at 448 lines), risking monolithic, hard-to-maintain test suites.

This task resolves these issues:
1. **Automated Test Codebase Index (`docs/product/architecture/test_index.json`):** Provide a machine-readable index mapping all test modules under `tests/` to their test category (`compliance`, `unit`, `integration`, `e2e`, `skills`), docstring summary, test classes/functions, referenced compliance markers (`@pytest.mark.compliance`), and content SHA-256 hash, placed side-by-side with `code_index.json` and integrated into the pre-check pipeline of `run_qa.py`.
2. **Test Module Size Limits & Guideline (`CDE-TST-011`):** Enforce a 400-line ceiling for test modules under `tests/`. Refactor existing oversized test modules (`test_layers.py` and `test_gameplay_loop.py`) into cohesive, scenario-focused test modules so zero whitelist exceptions are needed.
3. **Agent Directives & Test Skills Alignment:** Register `docs/product/architecture/test_index.json` in `.agents/AGENTS.md` and test-related skills as the primary lookup resource before reading test files.
4. **Index Utilization Metrics in `analyze-task-efficiency`:** Track and report how frequently agents consult `code_index.json` and `test_index.json` during tasks to measure index adoption and detect tasks with high orientation friction that failed to leverage the indices.

### 2. Functional & Technical Acceptance Criteria
- [ ] **Test Codebase Index Generation:**
  - `docs/product/architecture/test_index.json` is generated via a dedicated script (`scripts/update_test_index.py`).
  - The index extracts:
    - Test category (`compliance`, `unit`, `integration`, `e2e`, `skills`).
    - Docstring summary of the test module.
    - Test functions (`test_*`) and test classes (`Test*`).
    - Compliance rule IDs extracted from `@pytest.mark.compliance(...)` decorators.
    - SHA-256 content hash (normalized LF) for sync verification.
  - An automated compliance test `tests/compliance/code/test_test_index_sync.py` asserts:
    - Every `.py` file under `tests/` (except `__pycache__` and fixtures `conftest.py`) is indexed.
    - No orphaned entries exist.
    - SHA-256 hashes match disk state.
  - `run_qa.py` automatically updates or verifies `test_index.json` during pre-checks.
- [ ] **Test Module Size Limit (`CDE-TST-011`):**
  - Rule `CDE-TST-011: Test Module Size Limit` is added to `docs/engineering/guidelines/code/test_structure_guideline.md` capping test modules at 400 lines.
  - A compliance test `tests/compliance/code/test_test_module_size.py` enforces this limit across all files in `tests/`.
  - Existing oversized files are refactored to be <= 400 lines:
    - `tests/compliance/architecture/test_layers.py` (448 lines) split into focused modules (e.g. `test_layers_cleanliness.py` and `test_layers_dependencies.py`).
    - `tests/functional/integration/game/views/test_gameplay_loop.py` (405 lines) split or refactored into focused scenario tests.
- [ ] **Agentic Guidelines & Documentation:**
  - `.agents/AGENTS.md` (Directory & Resource Mapping) includes `docs/product/architecture/test_index.json`.
  - Skills `implement-functional-test` and `compliance-check` reference `test_index.json` to prevent blind test file inspections.
- [ ] **Index Utilization Tracking in `analyze-task-efficiency`:**
  - `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py` tracks inspections of `code_index.json` and `test_index.json`.
  - Reports include `code_index_inspections` and `test_index_inspections` metrics in text and JSON outputs.
  - Automated recommendations trigger if orientation overhead is high without index usage.
  - Associated tests in `tests/functional/skills/` are updated and pass.
- [ ] Full quality gate passes: `poetry run python run_qa.py` exits 0 with 100% compliance and >= 90% test coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Data Model: `docs/product/architecture/test_index.json`
```json
{
  "version": "1.0",
  "generated_at": "2026-09-24T08:00:00.000000+00:00",
  "tests": {
    "tests/compliance/architecture/test_layers_dependencies.py": {
      "summary": "Compliance tests for architectural layering and module dependency rules.",
      "category": "compliance",
      "compliance_rules": [
        "ARC-LAY-002-C-01",
        "ARC-LAY-003-C-01"
      ],
      "hash": "sha256:...",
      "test_cases": [
        "test_framework_does_not_import_game",
        "test_core_layer_isolation"
      ]
    }
  }
}
```

#### Target Files & Work Packages:
- **WP1: Test Codebase Index Generator & Sync Verification**
  - [NEW] `scripts/update_test_index.py` (AST extractor for test functions, classes, compliance markers, docstrings, and hashes).
  - [NEW] `tests/compliance/code/test_test_index_sync.py`.
  - [MODIFY] `run_qa.py` (call test index generator in pre-check phase alongside code_index generator).
  - [NEW] `docs/product/architecture/test_index.json`.
- **WP2: Test Module Size Guideline & Refactoring Oversized Tests**
  - [MODIFY] `docs/engineering/guidelines/code/test_structure_guideline.md` (Add rule `CDE-TST-011`).
  - [NEW] `tests/compliance/code/test_test_module_size.py`.
  - [MODIFY/SPLIT] `tests/compliance/architecture/test_layers.py` into focused compliance test files.
  - [MODIFY/SPLIT] `tests/functional/integration/game/views/test_gameplay_loop.py` into focused integration test files.
- **WP3: Agent Directives & Skills Updates**
  - [MODIFY] `.agents/AGENTS.md` (add `test_index.json` mapping in Section 0).
  - [MODIFY] `.agents/skills/implement-functional-test/SKILL.md`.
  - [MODIFY] `.agents/skills/compliance-check/SKILL.md`.
- **WP4: Index Utilization Tracking in `analyze-task-efficiency`**
  - [MODIFY] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`.
  - [MODIFY] `.agents/skills/analyze-task-efficiency/SKILL.md`.
  - [MODIFY] `tests/functional/skills/test_analyze_task_efficiency.py`.
- **WP5: Automated Index Synchronization in `init-session` Skill**
  - [MODIFY] `.agents/skills/init-session/SKILL.md` (mandate running code and test index sync scripts during session init step 1).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source & Utility Code Changes
- [x] `scripts/update_test_index.py`
- [x] `run_qa.py`
- [x] `docs/product/architecture/test_index.json`
- [x] `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`

#### Test Code Changes
- [x] `tests/compliance/code/test_test_index_sync.py`
- [x] `tests/compliance/code/test_test_module_size.py`
- [x] `tests/compliance/architecture/test_layers.py` (refactoring/splitting into test_layers_cleanliness.py & test_layers_dependencies.py)
- [x] `tests/functional/integration/game/views/test_gameplay_loop.py` (refactoring/splitting with test_gameplay_camera.py)
- [x] `tests/skills/test_analyze_task_efficiency.py`

#### Documentation & Guidelines
- [x] `docs/engineering/guidelines/code/test_structure_guideline.md` (Rule CDE-TST-011)
- [x] `.agents/AGENTS.md`
- [x] `.agents/skills/implement-functional-test/SKILL.md`
- [x] `.agents/skills/compliance-check/SKILL.md`
- [x] `.agents/skills/analyze-task-efficiency/SKILL.md`
- [x] `.agents/skills/init-session/SKILL.md`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Implemented `scripts/update_test_index.py` with AST parser extracting module summary, test cases, and compliance markers.
  - Excluded `tests/resources/` (mock fixtures) and `conftest.py` from index.
  - Generated initial `docs/product/architecture/test_index.json`.
  - Added `auto_update_test_index()` to `run_qa.py` pre-check pipeline.
  - Implemented compliance test `tests/compliance/code/test_test_index_sync.py` and verified passing state with targeted pytest and pyright.
- **WP2 Completed:**
  - Defined rule `CDE-TST-011: Test Module Size Limit` in `docs/engineering/guidelines/code/test_structure_guideline.md`.
  - Implemented compliance test `tests/compliance/code/test_test_module_size.py` verifying no test module under `tests/` exceeds 400 lines (0 whitelist exceptions).
  - Refactored oversized `tests/compliance/architecture/test_layers.py` (448 lines) into `test_layers_cleanliness.py` (190 lines) and `test_layers_dependencies.py` (260 lines).
  - Refactored oversized `tests/functional/integration/game/views/test_gameplay_loop.py` (406 lines) by extracting camera integration tests into `test_gameplay_camera.py` (112 lines), bringing `test_gameplay_loop.py` down to 322 lines.
  - Verified 100% pass on all new/refactored test modules with Pyright, Ruff, and Pytest.
- **WP3 Completed:**
  - Registered `docs/product/architecture/test_index.json` in `.agents/AGENTS.md` under Core Engine Framework resources.
  - Updated `.agents/skills/implement-functional-test/SKILL.md` to mandate consulting `test_index.json` and adhering to `CDE-TST-011`.
  - Updated `.agents/skills/compliance-check/SKILL.md` to reference `code_index.json` and `test_index.json`.
- **WP4 Completed:**
  - Added `code_index_inspections` and `test_index_inspections` to `TaskEfficiencyReport` in `.agents/skills/analyze-task-efficiency/scripts/analyze_task_efficiency.py`.
  - Integrated Codebase & Test Index Utilization section in markdown reporting and added automated heuristic recommendation if high orientation occurs without index inspection.
  - Updated `tests/skills/test_analyze_task_efficiency.py` with synthetic index view verification (6/6 passing).
  - Updated `.agents/skills/analyze-task-efficiency/SKILL.md`.
- **WP5 Completed:**
  - Updated `.agents/skills/init-session/SKILL.md` Step 1 to mandate running `update_code_index.py` and `update_test_index.py` during onboarding and consulting both index files.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] `poetry run pytest tests/compliance/code/test_test_index_sync.py`
- [x] `poetry run pytest tests/compliance/code/test_test_module_size.py`
- [x] `poetry run pytest tests/skills/test_analyze_task_efficiency.py`
- [x] `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Zero test files > 400 lines in `tests/`.
- [x] `test_index.json` 100% in sync with disk under `docs/product/architecture/test_index.json`.
- [x] `analyze-task-efficiency` accurately measures and reports `code_index_inspections` and `test_index_inspections`.
- [x] Full coverage >= 90%.

### 3. Test & Verification Output
```text
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-122-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
