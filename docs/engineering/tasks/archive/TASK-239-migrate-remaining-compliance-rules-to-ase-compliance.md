---
id: TASK-239
title: migrate-remaining-compliance-rules-to-ase-compliance
type: task
status: planned
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-239: Migrate remaining static compliance test suites to ase-compliance rules (built-in and project-specific), updating target_rules.md and retiring redundant pytest compliance tests."
tags: [task, harness_optimization, compliance, static_analysis, ast, tooling]
---

# TASK-239: Migrate Remaining Compliance Rules to ASE Compliance Framework

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Requirement: None (Internal Developer Tooling / Harness Optimization)
  - Bug Report: None
  - ADR (Architecture Decision Record): [tools/ase_compliance/docs/architecture.md](../../../../tools/ase_compliance/docs/architecture.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../../docs/engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `154e7a8d-7b5a-42f0-bcd0-52d4adb6e5e4`
  - **Implementation Conversation ID:** `536ba013-a3b7-4b41-84f2-19d232a6141a`
  - **Retrospective Conversation ID:** `536ba013-a3b7-4b41-84f2-19d232a6141a`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-239-preparation-logs.zip](./TASK-239-preparation-logs.zip)
    - Implementation Logs: [TASK-239-logs.zip](./TASK-239-logs.zip)
    - Retrospective Logs: [TASK-239-retro-logs.zip](./TASK-239-retro-logs.zip)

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
Migrate the remaining static compliance rules currently tested via slow, context-flooding pytest suites under `tests/compliance/` into the newly implemented `ase-compliance` static analysis tool. Implement general built-in rules under `tools/ase_compliance/builtin_rules/` and project-specific rules under `rules/compliance/` according to `tools/ase_compliance/docs/target_rules.md`, update documentation, and retire or streamline the legacy pytest tests.

### 2. Functional & Technical Acceptance Criteria
- [x] Migrate candidate rules outlined in [tools/ase_compliance/docs/target_rules.md](../../../../tools/ase_compliance/docs/target_rules.md):
  - **Code Quality Built-ins (`tools/ase_compliance/builtin_rules/code/`):**
    - `CDE-PYT-001`: Keyword-Only Arguments Policy
    - `CDE-PYT-005`: Pathlib Enforcement (`os.path` prohibition)
    - `CDE-PYT-006`: Logging Enforcement (prohibit raw `print`)
    - `CDE-PYT-008`: Prohibit Dynamic `hasattr`/`getattr` in Production Code
    - `CDE-PYT-010`: Prohibit Dynamic Runtime Event/Domain Mutation (`object.__setattr__`)
    - `CDE-PYT-015`: Prohibit Dynamic Import Bypass (`importlib.import_module`)
    - `CDE-PYT-017`: Semantic AST Refactoring Mandate
  - **Project-Specific Code Rules (`rules/compliance/code/`):**
    - `CDE-PYT-004`: PAC Exception Hierarchy (`EngineError` inheritance)
  - **Architecture Rules (`rules/compliance/architecture/`):**
    - `ARC-LAY-002`: Framework and Game Layer Isolation
    - `ARC-LAY-011`: Reactive Encapsulation & EventBus Boundary
  - **Test Suite Rules (`tools/ase_compliance/builtin_rules/tests/`):**
    - `CDE-TST-001`: Mandatory Bi-Directional Unit Test Path Mirroring
    - `CDE-TST-014`: Central Test Path Constants Enforcement
  - **Documentation & Workflow Rules (`tools/ase_compliance/builtin_rules/docs/`):**
    - `DOC-TSK-001`: Task Document Structure and Section Completeness
    - `DOC-GEN-001`: Strictly Prohibit Conversational German in Code & Documentation
- [x] Implement unit tests for each migrated rule under `tests/tools/ase_compliance/` (for built-in rules) and `tests/tools/compliance_rules/` (for project-specific custom rules).
- [x] Retire or deprecate corresponding legacy pytest tests in `tests/compliance/` to avoid redundant double-execution in QA runs.
- [x] Support category-based export in `ase-compliance docs` (e.g. `--output-dir docs/engineering/guidelines/ --split-categories`) generating clean per-category Markdown files (`code.md`, `architecture.md`, `tests.md`, `docs.md`, `designer.md`).
- [x] Create concise `docs/engineering/guidelines/README.md` defining how rules are governed, authored, tested, and exported from `ase-compliance`.
- [x] Delete legacy static guideline documents under `docs/engineering/guidelines/` (since git history preserves them and `ase-compliance` is now the single source of truth).
- [x] Update checklist in `tools/ase_compliance/docs/target_rules.md`.
- [x] Full project verification passes cleanly: `poetry run python run_qa.py` (including `--preflight`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Work Package Decomposition:**
  - **WP1: General Python AST Code Rules Migration (CDE-PYT-*)**
    - Built-in rules: `CDE-PYT-001`, `CDE-PYT-005`, `CDE-PYT-006`, `CDE-PYT-008`, `CDE-PYT-010`, `CDE-PYT-015`
    - Custom rule: `CDE-PYT-004` (Exception hierarchy)
    - Unit tests: `tests/tools/ase_compliance/test_code_rules.py`, `tests/tools/compliance_rules/test_exception_hierarchy_rule.py`
  - **WP2: Architecture & Dependency Rules Migration (ARC-*)**
    - Built-in / Custom rules: `ARC-CYC-001`, `ARC-LAY-002`, `ARC-LAY-003`, `ARC-MAP-001`, `ARC-IDX-001`
    - Unit tests under `tests/tools/compliance_rules/`
  - **WP3: Test Suite & Documentation/Workflow Rules Migration (CDE-TST-* & DOC-*)**
    - Test rules: `CDE-TST-001`, `CDE-TST-003`, `CDE-TST-005`
    - Doc/Task rules: `DOC-TSK-001`, `DOC-TSK-002`, `DOC-TSK-003`, `DOC-TSK-004`, `DOC-GEN-001`, `DOC-GDL-001`
    - Unit tests under `tests/tools/ase_compliance/`
  - **WP4: Legacy Cleanup, Docs Sync & Full QA Verification**
    - Enhance `ase-compliance docs` CLI to support `--output-dir` and per-category exports (`--split-categories`).
    - Generate category-split guidelines under `docs/engineering/guidelines/` (`code.md`, `architecture.md`, `tests.md`, `docs.md`, `designer.md`).
    - Author concise `docs/engineering/guidelines/README.md` documenting rule definition, authoring, and SSoT workflow.
    - Remove legacy static guideline files in `docs/engineering/guidelines/architecture/`, `docs/engineering/guidelines/code/`, and `docs/engineering/guidelines/document/`.
    - Retire migrated tests under `tests/compliance/`.
    - Update `target_rules.md` checklist.
    - Run full `poetry run python run_qa.py`.

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `tools/ase_compliance/builtin_rules/code/python_rules.py` | Source (New) | 0 | ~200 | Decompose into focused rule modules |
  | `tools/ase_compliance/builtin_rules/tests/test_rules.py` | Source (New) | 0 | ~180 | Keep |
  | `tools/ase_compliance/builtin_rules/docs/doc_rules.py` | Source (New) | 0 | ~180 | Keep |
  | `rules/compliance/code/exception_hierarchy.py` | Source (New) | 0 | ~70 | Keep |
  | `rules/compliance/architecture/submodule_encapsulation.py` | Source (New) | 0 | ~90 | Keep |
  | `rules/compliance/architecture/reactive_encapsulation.py` | Source (New) | 0 | ~90 | Keep |
  | `tests/tools/ase_compliance/test_builtin_code_rules.py` | Test (New) | 0 | ~150 | Keep |
  | `tests/tools/ase_compliance/test_builtin_test_rules.py` | Test (New) | 0 | ~120 | Keep |
  | `tests/tools/ase_compliance/test_builtin_doc_rules.py` | Test (New) | 0 | ~140 | Keep |
  | `tests/tools/compliance_rules/test_arch_rules.py` | Test (New) | 0 | ~150 | Keep |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: Built-in Rules**
  - [NEW] `tools/ase_compliance/builtin_rules/code/...`
  - [NEW] `tools/ase_compliance/builtin_rules/tests/...`
  - [NEW] `tools/ase_compliance/builtin_rules/docs/...`
- [ ] **Component: Custom Project Rules**
  - [NEW] `rules/compliance/code/exception_hierarchy.py`
  - [NEW] `rules/compliance/architecture/submodule_encapsulation.py`
  - [NEW] `rules/compliance/architecture/reactive_encapsulation.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit Tests**
  - [NEW] `tests/tools/ase_compliance/...`
  - [NEW] `tests/tools/compliance_rules/...`

### 3. Execution Log / Notes

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/tools/ase_compliance/ tests/tools/compliance_rules/`
- [x] **Static Code Analysis (Linting/Formatting & Preflight):** `poetry run python run_qa.py --preflight`
- [x] **Monolithic QA Gate:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
  SUMMARY (132.81s elapsed)
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  ASE Static Compliance Check
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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
- **User Turns / Agent Steps:** 8 user turns / 200 agent steps
- **Phases (Tools & Turns):** Prep: 35 tools (7 user turns) | Impl: 140 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 14 calls (before first code edit) | Prep Orient: 35 calls
- **Total Tool Invocations:** 175
- **Top Tools:** `run_command`: 88 (50.3%), `read_file`: 45 (25.7%), `write_file`: 22 (12.6%), `edit_file`: 20 (11.4%)
- **Code Churn:** +1290 / -165 lines (Net: +1125, Total: 1455 across 21 files)
- **Read-to-Write Ratio:** 2.20 | **AST-to-View Ratio:** 0.00 | **Targeted Inspection Ratio:** 0.00

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (14 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Frequent file re-editing detected (9 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (45 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Dynamic Rule Documentation with Frontmatter:** When generating guideline markdown documentation dynamically from code (`ase-compliance docs`), ensure the exporter outputs compliant YAML frontmatter (`id`, `title`, `type`, `status`, `description`, `tags`) so downstream documentation compliance checks (`DOC-GEN-002`) remain green out of the box.
- **Single Source of Truth (SSoT) Simplification:** Defining compliance rules directly in Python `Rule` classes eliminates synchronization drift between guidelines and checking logic, while allowing category-split markdown files to serve as clean human-readable reference docs.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-239-logs.zip` and place it in the archive directory.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

