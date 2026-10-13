---
id: TASK-194
title: enforce-unique-scene-drawing-identifiers
type: task
status: IN_PROGRESS
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-194: Enforce unique non-empty scene drawing IDs within scenes via pacframework.testing validator, pytest compliance plugin, and update demo game scenes."
tags: [task, feature_implementation, testing, compliance, scenes, drawings]
---

# TASK-194: Enforce Unique Scene Drawing Identifiers

## metadata
- **Status:** IN_PROGRESS
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-DSN3-scene-designer-phase3.md](../../../product/requirements/REQ-DSN3-scene-designer-phase3.md) (`REQ-DSN3-001`)
  - Active Guidelines: [docs/engineering/guidelines/architecture/game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md), [docs/engineering/guidelines/code/python_coding_guideline.md](../../guidelines/code/python_coding_guideline.md), [docs/engineering/guidelines/code/test_structure_guideline.md](../../guidelines/code/test_structure_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `ed94235d-54cc-40d7-b770-2162ae8ac728`
  - **Design & Thought Log:** [TASK-194-thoughts.md](../../../scratch/TASK-194-thoughts.md)
  - **Execution Logs Archive:** [TASK-194-logs.zip](./TASK-194-logs.zip)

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
Ensure that every scenery drawing defined inside a scene file possesses a non-empty, unique identifier within that scene. Implement a reusable validator `validate_scene_drawing_ids` in `pacframework.testing.validators_scenes`, integrate it into `pacframework.testing.pytest_plugin` under compliance ID `ARC-GAM-005-C-01`, verify failure on invalid demo game scene definitions (e.g. un-identified lanterns and duplicate `chimney_smoke` in `room_street.yaml`), and update `demo_game` scene definitions to pass cleanly.

### 2. Functional & Technical Acceptance Criteria
- [ ] A new guideline rule `ARC-GAM-005` ("Unique Scene Drawing Identifiers") is defined in `docs/engineering/guidelines/architecture/game_architecture_guideline.md`.
- [ ] `pacframework.testing.validators_scenes` exposes `validate_scene_drawing_ids(*, scenes_dir: Path) -> None`:
  - Inspects all `.yaml`, `.yml`, and `.json` scene files under `scenes_dir`.
  - Asserts that every drawing in `scenery.drawings` has a non-empty `id`.
  - Asserts that all drawing IDs within the same scene definition are strictly unique (no duplicates).
  - Collects and reports all offending files, missing IDs, and duplicate IDs with descriptive error messages.
- [ ] `pacframework.testing.pytest_plugin` automatically collects and executes `test_scene_drawing_ids` (`ARC-GAM-005-C-01`) for any game root with a configured `scenes_dir`.
- [ ] Unit tests in `tests/functional/unit/pacframework/testing/test_validators_scenes.py` verify that `validate_scene_drawing_ids`:
  - Passes when all drawings have unique IDs.
  - Fails when a drawing lacks an `id` (omitted or null).
  - Fails when two drawings share the same `id`.
- [ ] The compliance check fails on `demo_game/assets/data/scenes/room_street.yaml` before fixes due to:
  - Missing IDs on the two lantern drawings.
  - Duplicate ID `chimney_smoke` on the two smoke drawings.
- [ ] `demo_game/assets/data/scenes/room_street.yaml` is updated with canonical unique IDs (`lantern_1`, `lantern_2`, `chimney_smoke_1`, `chimney_smoke_2`).
- [ ] All QA checks pass across the entire workspace (`poetry run python run_qa.py`).

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Guideline Definition:**
  - Add `ARC-GAM-005` in `docs/engineering/guidelines/architecture/game_architecture_guideline.md` with checklist item `ARC-GAM-005-C-01` (`Type: Test`).
- **Validator Module (`src/pacframework/testing/validators_scenes.py`):**
  - Implement `validate_scene_drawing_ids(*, scenes_dir: Path) -> None`.
  - Export from `src/pacframework/testing/__init__.py`.
- **Pytest Plugin Integration (`src/pacframework/testing/pytest_plugin.py`):**
  - In `PACComplianceFile.collect`, add `test_scene_drawing_ids` marked with `@pytest.mark.compliance("ARC-GAM-005-C-01")` when `config.scenes_dir` exists.
- **Target Files & Work Packages:**
  - **WP1: Guideline & Framework Validator**
    - Guideline: `docs/engineering/guidelines/architecture/game_architecture_guideline.md`
    - Source: `src/pacframework/testing/validators_scenes.py`, `src/pacframework/testing/__init__.py`, `src/pacframework/testing/pytest_plugin.py`
    - Tests: `tests/functional/unit/pacframework/testing/test_validators_scenes.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Demo Game Compliance & Scene Updates**
    - Source: `demo_game/assets/data/scenes/room_street.yaml`
    - Tests: `demo_game/tests/compliance/test_game_compliance.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py` -> `git commit`

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacframework/testing/validators_scenes.py` | Source | 0 (New) | ~60 | Keep (<400 LOC) |
  | `src/pacframework/testing/pytest_plugin.py` | Source | 317 | ~20 | Keep (<350 LOC, <400 LOC ceiling) |
  | `src/pacframework/testing/__init__.py` | Source | 42 | ~4 | Keep (<400 LOC) |
  | `tests/functional/unit/pacframework/testing/test_validators_scenes.py` | Test | 0 (New) | ~70 | Keep (<400 LOC) |
  | `docs/engineering/guidelines/architecture/game_architecture_guideline.md` | Doc | 134 | ~25 | Keep |
  | `demo_game/assets/data/scenes/room_street.yaml` | Data | 234 | ~4 | Keep |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked guidelines.

### 2. Implementation Checklist & Files Changed
- [x] **Component: Guideline & Validator (WP1)**
  - [MODIFY] `docs/engineering/guidelines/architecture/game_architecture_guideline.md`
  - [NEW] `src/pacframework/testing/validators_scenes.py`
  - [MODIFY] `src/pacframework/testing/__init__.py`
  - [MODIFY] `src/pacframework/testing/pytest_plugin.py`
  - [NEW] `tests/functional/unit/pacframework/testing/test_validators_scenes.py`
- [ ] **Component: Demo Game Compliance (WP2)**
  - [MODIFY] `demo_game/assets/data/scenes/room_street.yaml`

### 3. Execution Log & Work Package Notes
- **WP1 Completed:**
  - Added guideline rule `ARC-GAM-005` in `game_architecture_guideline.md`.
  - Implemented `validate_scene_drawing_ids` in `src/pacframework/testing/validators_scenes.py` with decomposed private helpers (`_validate_single_scene_file`, `_validate_scene_drawing_list`).
  - Exported `validate_scene_drawing_ids` in `src/pacframework/testing/__init__.py`.
  - Added `test_scene_drawing_ids` compliance check under `ARC-GAM-005-C-01` in `src/pacframework/testing/pytest_plugin.py` (decomposed `PACComplianceFile.collect` with helper `_collect_config_items` to maintain clean complexity).
  - Authored comprehensive test suite in `tests/functional/unit/pacframework/testing/test_validators_scenes.py` (6 test cases, all passing).
  - Confirmed compliance failure on un-fixed `demo_game/assets/data/scenes/room_street.yaml` (missing IDs for lanterns, duplicate `chimney_smoke` IDs).
  - Static preflight check passed cleanly.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/testing/`
- [ ] **Demo Game Compliance:** `poetry run pytest demo_game/tests/compliance/`
- [ ] **Static Code Analysis (Preflight):** `poetry run python run_qa.py --preflight`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Zero positional arguments policy (`*` keyword-only arguments).
- [ ] Module size limit $\le 400$ LOC verified.
- [ ] Test coverage meets $\ge 90\%$.

### 3. Test & Verification Output
```bash
# Output from poetry run python run_qa.py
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
- [ ] Zip the conversation log folder to `TASK-194-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section.
- [ ] Commit the completed task markdown file and logs archive.
