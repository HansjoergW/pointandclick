---
id: TASK-219
title: Graduate High-Recurrence Lessons Learned and Clean Operational Buffer
type: task
status: validating
task_type: HARNESS_OPTIMIZATION
description: "Graduate high-recurrence lessons learned into formal PySide6 and architecture guidelines, retire historical one-time incidents, and clean the operational lessons buffer."
tags: [task, harness_optimization, guidelines, lessons_learned, compliance]
---

# TASK-219: Graduate High-Recurrence Lessons Learned and Clean Operational Buffer

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:** 
  - Active Guidelines: [doc/engineering/guidelines/](../../guidelines/)
  - Source File: [docs/engineering/lessons_learned.md](../../lessons_learned.md)
  - Target Guidelines:
    - [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md) (`CDE-QT6-008`, `CDE-QT6-009`, `CDE-QT6-010`, `CDE-QT6-011`)
    - [designer_architecture_guideline.md](../../guidelines/architecture/designer_architecture_guideline.md) (`DES-ARC-004`)
    - [test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md) (`CDE-TST-001`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `bf0926a3-d956-4a28-9da2-efe7b33ef9fd`
  - **Implementation Conversation ID:** `bf0926a3-d956-4a28-9da2-efe7b33ef9fd`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-219-preparation-logs.zip](./TASK-219-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-219-logs.zip](./TASK-219-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-219-retro-logs.zip](./TASK-219-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` first to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Map symbol signatures, bodies, inheritance, and test suites strictly via `inspect_ast.py` (`symbol`, `find`, `signature`, `tests`) or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Audit, graduate, and clean up the operational lessons learned buffer (`docs/engineering/lessons_learned.md`). Move high-recurrence operational knowledge (`LL-IMP-007`, `LL-IMP-008`, `LL-IMP-014`, `LL-IMP-018`) into formal rules in `python_pyside6_guideline.md` (`CDE-QT6-008` through `CDE-QT6-011`) with associated compliance checks in `tests/compliance/code/test_pyside6_guidelines.py`. Align `test_structure_guideline.md` and `designer_architecture_guideline.md` with escalated planning and layout extraction heuristics (`LL-REV-003`, `LL-IMP-015`). Retire 9 one-time or already-solved historic entries (`LL-REV-001`, `LL-IMP-013`, `LL-TOL-001`, `LL-TOL-004`, `LL-TOL-005`, `LL-TOL-002`, `LL-TOL-003`, `LL-IMP-017`, `LL-IMP-011`), leaving a lean, high-signal buffer of 6 active gotchas.

### 2. Functional & Technical Acceptance Criteria
- [x] **Graduate PySide6 Rules (`CDE-QT6-008` - `CDE-QT6-011`):**
  - Add `CDE-QT6-008`: Keyword-Only Qt Slot Signatures and Lambda Signal Adapters.
  - Add `CDE-QT6-009`: Inverted Coordinate Mapping and Mock Scene Heights in Qt Canvas Tests.
  - Add `CDE-QT6-010`: Upfront Whitelisting of C++ Qt Binding Methods for Keyword-Only Compliance.
  - Add `CDE-QT6-011`: Disable stretchLastSection for Fixed Trailing Columns in Multi-Column TreeViews.
- [x] **Compliance Test Verification:**
  - Add automated compliance tests in `tests/compliance/code/test_pyside6_guidelines.py` decorated with `@pytest.mark.compliance` for the new rules.
- [x] **Guideline Alignment:**
  - Update `test_structure_guideline.md` (`CDE-TST-001`) with explicit planning checks against flat `tests/functional/<pkg>/` directories (`CDE-TST-001-C-03`).
  - Update `designer_architecture_guideline.md` (`DES-ARC-004`) to explicitly prohibit ad-hoc sprite/shadow calculations in editor presenter code.
- [x] **Streamline `docs/engineering/lessons_learned.md`:**
  - Mark graduated items in an explicit archive table referencing their target guideline IDs.
  - Retire 9 one-time or already-solved historic entries (`LL-REV-001`, `LL-IMP-013`, `LL-TOL-001`, `LL-TOL-004`, `LL-TOL-005`, `LL-TOL-002`, `LL-TOL-003`, `LL-IMP-017`, `LL-IMP-011`).
  - Retain the 6 active heuristic items (`LL-IMP-003`, `LL-IMP-006`, `LL-IMP-009`, `LL-IMP-010`, `LL-IMP-012`, `LL-IMP-016`).
- [x] **Deprecate Legacy `pacdesigner.canvas` & Enforce `canvaspane` Isolation:**
  - Mark all 26 modules under `src/pacdesigner/canvas/` as deprecated in module docstrings (`.. deprecated:: 0.2.0`).
  - Add compliance rule `DES-ARC-001-C-03` and automated test `test_canvaspane_never_imports_legacy_canvas` ensuring `canvaspane` has zero dependencies on legacy `canvas`.
- [x] **Quality Assurance:**
  - `poetry run python run_qa.py --preflight` and targeted compliance tests pass with 0 errors.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Work Packages
- **WP1: Guideline & Compliance Expansion**
  - Add rules `CDE-QT6-008` through `CDE-QT6-011` to `docs/engineering/guidelines/code/python_pyside6_guideline.md`.
  - Add corresponding compliance tests to `tests/compliance/code/test_pyside6_guidelines.py`.
  - Update `docs/engineering/guidelines/code/test_structure_guideline.md` and `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`.
- **WP2: Lessons Learned Streamlining**
  - Clean and reorganize `docs/engineering/lessons_learned.md`.
- **WP3: Legacy Canvas Deprecation & Isolation**
  - Mark 26 legacy `pacdesigner.canvas` modules as deprecated in module docstrings.
  - Add `DES-ARC-001-C-03` architectural isolation test ensuring `canvaspane` never imports `canvas`.
- **WP4: Full QA Gate & Verification**
  - Execute compliance tests and `run_qa.py --preflight`.

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| File Path | Current LOC | Estimated Addition | Target Max LOC | Status |
| :--- | :--- | :--- | :--- | :--- |
| `tests/compliance/code/test_pyside6_guidelines.py` | 128 | +40 | 168 | OK (<=400) |
| `tests/compliance/architecture/test_designer_layer_isolation.py` | 45 | +30 | 75 | OK (<=400) |
| `docs/engineering/guidelines/code/python_pyside6_guideline.md` | 242 | +126 | 368 | OK |
| `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` | 54 | +5 | 59 | OK |
| `docs/engineering/lessons_learned.md` | 389 | -186 | 203 | OK |

---

## II. HOW (Execution & Architecture Decisions)

### 1. Architectural Decisions & Structural Changes
- **Formalized PySide6 Invariants (`CDE-QT6-008` - `CDE-QT6-011`):** Codified slot keyword-only adapters, inverted canvas coordinate testing conventions, native C++ Qt method whitelisting requirements, and the multi-column tree view `stretchLastSection` rule directly in `python_pyside6_guideline.md`.
- **Automated AST Verification (`CDE-QT6-008-C-01` & `CDE-QT6-011-C-01`):** Added static AST tests inspecting `SceneTreeView` for `setStretchLastSection(False)` and inspecting all signal lambda adapters in `pacdesigner` for keyword-only argument invocations.
- **Bi-Directional Task Planning Guard (`CDE-TST-001-C-03`):** Explicitly added agent review verification check in `test_structure_guideline.md` to prevent flat unmirrored test directory proposals during task planning.
- **Legacy Canvas Deprecation & Isolation Guard (`DES-ARC-001-C-03`):** Marked all 26 modules under `src/pacdesigner/canvas/` with standard Sphinx `.. deprecated:: 0.2.0` notices scheduled for decommissioning in favor of `pacdesigner.canvaspane`. Added an architectural compliance test enforcing that `canvaspane` never imports from legacy `pacdesigner.canvas`.
- **Lessons Buffer Lean State:** Reduced active operational items from 21 to 6 high-signal items (`LL-IMP-003`, `LL-IMP-006`, `LL-IMP-009`, `LL-IMP-010`, `LL-IMP-012`, `LL-IMP-016`), with 6 items formally archived as graduated to guidelines.

### 2. Real-time File Modification Log
- `docs/engineering/tasks/active/TASK-219-graduate-high-recurrence-lessons-learned-and-cleanup.md`: Created active task.
- `docs/engineering/guidelines/code/python_pyside6_guideline.md`: Added rules `CDE-QT6-008` to `CDE-QT6-011` with examples and checklist items.
- `docs/engineering/guidelines/code/test_structure_guideline.md`: Updated `CDE-TST-001` with checklist item `CDE-TST-001-C-03`.
- `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`: Added `DES-ARC-001-C-03` checklist item for canvaspane isolation.
- `tests/compliance/code/test_pyside6_guidelines.py`: Added automated compliance tests for `CDE-QT6-011-C-01` and `CDE-QT6-008-C-01`.
- `tests/compliance/architecture/test_designer_layer_isolation.py`: Added `test_canvaspane_never_imports_legacy_canvas` (`DES-ARC-001-C-03`).
- `src/pacdesigner/canvas/`: Marked 26 modules as deprecated in module docstrings.
- `docs/engineering/lessons_learned.md`: Streamlined operational buffer to 6 active items and added graduated reference table.

---

## III. QA (Verification & Quality Gates)

### 1. Test Execution & Coverage
- `poetry run pytest tests/compliance/code/test_pyside6_guidelines.py`: 8 passed, 100% compliance.
- `poetry run pytest tests/compliance/architecture/test_designer_layer_isolation.py`: 2 passed, 100% compliance.
- `poetry run pytest tests/compliance/document/test_tasks.py`: 2 passed, 100% compliance.
- `poetry run pytest tests/compliance/`: 110 passed, 0 failures.

### 2. Static Analysis & Compliance Gates
- `poetry run python run_qa.py --preflight`:
  - Ruff Format Check (Framework & Demo Game): PASS
  - Ruff Lint Check (Framework & Demo Game): PASS
  - Pyright Type Check (Framework & Demo Game): PASS
- `manage_lessons.py list --active`: Exactly 6 active items reported, 0 errors.

---

## IV. Retrospective & Task Metrics

### 4. Actionable Lessons Learned for Repository
- **Automated AST-First Compliance:** When translating qualitative agent observations into guidelines, always prioritize deterministic AST compliance tests (`Type: Test`) over subjective `Type: Agent` reviews. Both lambda keyword adapters (`CDE-QT6-008`) and trailing header columns (`CDE-QT6-011`) were automated via static AST analysis without runtime test overhead.
- **Proactive Architectural Deprecation:** Mark legacy subsystems with standard Sphinx `.. deprecated::` notices and companion architectural isolation tests (`DES-ARC-001-C-03`) before full decommissioning to cleanly prevent new code from taking dependencies on deprecated packages.


