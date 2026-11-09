---
id: TASK-244
title: complete-compliance-migration-and-retire-legacy-test-directory
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-244: Complete the 100% migration of all remaining compliance tests and checks from tests/compliance/ into ase-compliance (built-in and project-specific rules), retire the tests/compliance/ directory entirely, adapt run_qa.py, and generate an exhaustive final Markdown traceability report for all 93 original rules and 117 checklist items."
tags: [task, harness_optimization, compliance, static_analysis, ast, tooling, guidelines, full_migration, traceability]
---

# TASK-244: Complete Compliance Migration & Retire Legacy Compliance Directory

## metadata
- **Status:** PLANNED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Harness Optimization)
  - Bug Report: None
  - ADR (Architecture Decision Record): [tools/ase_compliance/docs/architecture.md](../../../../tools/ase_compliance/docs/architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../../docs/engineering/guidelines/)
  - Historical Guideline Rules Matrix: [tools/ase_compliance/docs/guidelines_source_matrix.json](../../../../tools/ase_compliance/docs/guidelines_source_matrix.json)
  - Preceding Tasks: TASK-238, TASK-239, TASK-243
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `3b1bcb2d-e864-4cec-a1b7-531df1560cc7`
  - **Implementation Conversation ID:** `None`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
    - Retrospective Logs: None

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

### 1. Goal
Complete the 100% migration of all remaining compliance checks from `tests/compliance/` so that **`tests/compliance/` is completely emptied and deleted from the repository**. Every check from the original 93 guideline rules must be migrated into either a generic built-in rule under `tools/ase_compliance/builtin_rules/` or a domain-specific project rule under `rules/compliance/` (with dedicated unit tests for every rule). Finally, update `run_qa.py` to retire the pytest compliance step, regenerate the guidelines markdown files, and produce an exhaustive Markdown report proving the exact new location of **all 93 historical rules and 117 checklist items**.

---

### 2. Mandatory End-State Conditions (Zero Tolerances)
1. **The directory `tests/compliance/` must no longer exist.**
2. **Every single check from the original guidelines** must have a documented, verifiable implementation in either:
   - `tools/ase_compliance/builtin_rules/` (for generic Python & ASE guidelines)
   - `rules/compliance/` (for Point & Click domain, PySide6 GUI, and narrative engine rules)
   - Continuous static tooling configuration (Ruff complexity, Pyright, Poetry)
3. **`run_qa.py` must no longer invoke `pytest tests/compliance/`.** Static compliance is validated solely through `ase-compliance check` in preflight and full QA.
4. **Dedicated Final Report:** A comprehensive Markdown report at `docs/engineering/reports/compliance_migration_final_report.md` detailing every historical rule ID, original title, original file, exact target rule class, target category, and unit test verification path.

---

### 3. Detailed Work Packages (Structured Migration Groups)

To ensure clean, verifiable, and manageable execution, the remaining 26 test files are grouped into sequential Work Packages:

#### **WP1: Python AST Code Quality & Shims (Built-in Rules)**
*Target files in `tests/compliance/`:*
- `code/test_no_backwards_compatibility_shims.py` (`CDE-PYT-009`)
- `code/test_python_ast_rules.py` (remaining checks: broad exceptions `CDE-PYT-012`, abstract collections `CDE-PYT-013`, predicate naming `CDE-PYT-015`)
- `code/test_parameter_encapsulation.py` (`CDE-PYT-008` parameter encapsulation)
- `code/test_packaging_compliance.py` (`CDE-PYT-004` / `CDE-PYT-019`)
- `test_tool_config_compliance.py` (`CDE-PYT-020`)
- `code/test_code_complexity.py` (`CDE-PYT-006`)
*Target Implementation:*
- `tools/ase_compliance/builtin_rules/code/`
- Unit tests in `tests/tools/ase_compliance/test_builtin_code_rules.py`
- Delete files from `tests/compliance/` upon green unit tests and preflight check.

---

#### **WP2: Docstrings & Documentation Lifecycle (Built-in Rules)**
*Target files in `tests/compliance/`:*
- `code/test_docstring_completeness.py` (`CDE-PYT-016` Google docstrings)
- `code/test_docstring_exceptions.py` (`CDE-PYT-010` exception docs)
- `document/test_markdown_svg.py` (`DOC-GEN-001` SVG embedding)
- `document/test_tasks.py` (`DOC-TSK-001`..`005` branch matching, bug reproduction WP, loop detector)
- `code/test_semantic_docstring_judge.py` & `support/docstring_cache.py` (move judge harness to dedicated `tools/docstring_judge/`)
*Target Implementation:*
- `tools/ase_compliance/builtin_rules/docs/` & `tools/ase_compliance/builtin_rules/code/`
- Unit tests in `tests/tools/ase_compliance/`
- Delete files from `tests/compliance/`.

---

#### **WP3: Test Suite Architecture & Mirroring Rules (Built-in Rules)**
*Target files in `tests/compliance/`:*
- `code/test_test_structure.py` (`CDE-TST-001`..`007`, `CDE-TST-010`, `CDE-TST-013` directory whitelisting, scenario docs, unit test imports)
- `code/test_coverage_compliance.py` (`CDE-TST-005` coverage thresholds)
- `code/test_keyword_only_calls.py` (remaining tests: prefix and event heuristics)
- `support/config_loader.py` & `support/test_compliance_config_loader.py`
*Target Implementation:*
- `tools/ase_compliance/builtin_rules/tests/`
- Unit tests in `tests/tools/ase_compliance/test_builtin_test_rules.py`
- Delete files from `tests/compliance/`.

---

#### **WP4: Engine Architecture & Submodule Encapsulation (Project-Specific Rules)**
*Target files in `tests/compliance/`:*
- `architecture/test_layers_dependencies.py` (remaining checks: no Arcade in models `ARC-LAY-004`, protocol drawables, naming conventions `ARC-LAY-007`, event directory `ARC-LAY-010`)
- `architecture/test_layers_cleanliness.py` (remaining checks: framework root cleanliness `ARC-LAY-001`, data path restrictions `ARC-LAY-003`)
- `architecture/test_submodule_encapsulation.py` (`ARC-LAY-013` private submodules & `ARC-LAY-014` bidirectional isolation)
- `architecture/test_event_driven_architecture.py` (`ARC-LAY-009` EventBus handlers)
*Target Implementation:*
- `rules/compliance/architecture/`
- Unit tests in `tests/tools/compliance_rules/test_arch_rules.py`
- Delete files from `tests/compliance/`.

---

#### **WP5: Game, Narrative & Scene Designer Architecture (Project-Specific Rules)**
*Target files in `tests/compliance/`:*
- `architecture/test_game_architecture_rules.py` (`ARC-GAM-001`..`004` render/state separation, walk-to transitions, UI sections, registries)
- `code/test_narrative_rules.py` (`CDE-INK-001`..`003` ink state authority, declarative actions, knot validation)
- `architecture/test_designer_architecture_compliance.py` (`DES-ARC-002`, `DES-ARC-004` UI direct mutation prohibition, framework layout reuse)
- `document/test_asset_catalog.py` (`DOC-AST-001`, `DOC-AST-002` runtime resource placement)
*Target Implementation:*
- `rules/compliance/game/` & `rules/compliance/designer/`
- Unit tests in `tests/tools/compliance_rules/`
- Delete files from `tests/compliance/`.

---

#### **WP6: Specification Governance & Traceability (Project-Specific Rules)**
*Target files in `tests/compliance/`:*
- `document/test_spec_feature_hashes.py` (`DOC-SPC-002` feature & constraint hierarchy, status, and content hashes)
- `document/test_spec_traceability.py` (`DOC-SPC-003`, `DOC-SPC-004` test marker resolution & context traceability)
- `document/test_spec_support.py` (shared parser utilities moved to `rules/compliance/spec/support.py`)
*Target Implementation:*
- `rules/compliance/spec/`
- Unit tests in `tests/tools/compliance_rules/test_spec_rules.py`
- Delete files from `tests/compliance/`.

---

#### **WP7: Complete Retirement of `tests/compliance/` & `run_qa.py` Adaptation**
- Verify that `tests/compliance/` is completely empty.
- Delete the empty directory tree `tests/compliance/`.
- Update `tools/runqa/runner.py` and `run_qa.py` to remove the `"Pytest Compliance (Framework)"` step.
- Update `pyproject.toml` and test indexes (`scripts/update_test_index.py`).
- Run `poetry run python -m tools.ase_compliance docs --output-dir docs/engineering/guidelines --split-categories`.

---

#### **WP8: Final Traceability Audit Report & Monolithic QA Gate**
- Run an exhaustive audit script that parses `tools/ase_compliance/docs/guidelines_source_matrix.json`.
- Author the definitive report: `docs/engineering/reports/compliance_migration_final_report.md`.
  - Must include an unbroken Markdown table listing **all 93 rules and 117 checklist items**.
  - For every rule, list: Original Rule ID, Original Title, Original Guideline, Target Scope (Built-in / Project / Tooling), Implementing Python Class, and Unit Test File Path.
  - Zero rules marked as "legacy pytest" or "pending".
- Execute full `poetry run python run_qa.py` with 100% green pass.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Built-in Rules (`tools/ase_compliance/builtin_rules/`)**
- [ ] **Component: Project-Specific Rules (`rules/compliance/`)**
- [ ] **Component: QA Runner (`tools/runqa/runner.py`)**

#### Test Code Changes
- [ ] **Unit Tests (`tests/tools/ase_compliance/` & `tests/tools/compliance_rules/`)**
- [ ] **Complete Retirement of `tests/compliance/`**

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/tools/ase_compliance/ tests/tools/compliance_rules/`
- [ ] **Preflight QA Check:** `poetry run python run_qa.py --preflight`
- [ ] **Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected.
- [ ] Test coverage meets the framework's threshold requirements (90%+).
- [ ] `tests/compliance/` does not exist on disk.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon QA completion
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** None
- **Tool Distribution:** None
- **Code Churn:** None

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** None
- **Inspection Loops:** None

### 3. Detected Recurrences & Lessons Evaluated
- None

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-244-logs.zip` and place it in the archive directory.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
