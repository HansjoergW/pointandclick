---
id: TASK-210
title: automate-designer-architecture-guidelines-and-compliance-checks
type: task
status: COMPLETED
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-210: Convert Agent-only checklist items in designer_architecture_guideline.md to automated compliance tests."
tags: [task, harness_optimization, compliance, pacdesigner, guidelines, ast]
---

# TASK-210: Automate Designer Architecture Guidelines and Compliance Checks

## metadata
- **Status:** COMPLETED
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/architecture/designer_architecture_guideline.md](../../guidelines/architecture/designer_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** `5856755f-5c92-4fda-b2d1-96ab74e26b23`
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: [TASK-210-logs.zip](./TASK-210-logs.zip)
    - Retrospective Logs: None

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Currently, `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` contains checklist rules marked mostly as `Type: Agent` (`DES-ARC-001-C-01`, `DES-ARC-002-C-01`, `DES-ARC-003-C-01`, `DES-ARC-004-C-01`, `DES-ARC-004-C-02`), which cannot be verified automatically in the CI pipeline or pre-flight checks. Furthermore, redundant items exist (e.g. `DES-ARC-001-C-01` manual inspection vs `DES-ARC-001-C-02` automated test), and `DES-ARC-003-C-01` lacks an automated compliance test against `scene.schema.json`. This task implements automated compliance tests in `tests/compliance/` (e.g. AST inspection of direct scene mutation, layer boundary checks, YAML scene schema validation, and layout delegation) and updates all guideline checklist items to `Type: Test`.

### 2. Functional & Technical Acceptance Criteria
- [x] Layer isolation rule `DES-ARC-001` is consolidated:
  - Merge redundant manual item `DES-ARC-001-C-01` into `DES-ARC-001-C-02` (verified by `tests/compliance/architecture/test_designer_layer_isolation.py::test_pacframework_never_imports_pacdesigner`).
  - Keep `DES-ARC-001-C-03` for verifying `canvaspane` never imports deprecated `pacdesigner.canvas`.
- [x] State decoupling rule `DES-ARC-002` is tested via AST (`DES-ARC-002-C-01` -> `Type: Test`):
  - UI components in active `src/pacdesigner/` packages (`canvaspane`, `inspector`, `hierarchy`, `app`, excluding deprecated `canvas`) do not directly mutate scene models (`SceneModel`, `SceneryModel`, `WalkboxModel`, `HotspotModel`, etc.) without routing via `DocumentContext` or `QUndoCommand`.
- [x] Flow coordinates persistence rule `DES-ARC-003` is automated (`Type: Test`):
  - `DES-ARC-003-C-01`: Add automated compliance test validating all workspace scene YAML/JSON files against `data/schemas/scene.schema.json`.
  - `DES-ARC-003-C-02`: Officially link/alias to existing flow format test `tests/compliance/document/test_yaml_coordinate_format.py` (decorated with `@pytest.mark.compliance("DES-ARC-003-C-02")` alongside `DOC-AST-003-C-01`).
- [x] Framework layout reuse rule `DES-ARC-004` is tested via AST (`DES-ARC-004-C-01` & `DES-ARC-004-C-02` -> `Type: Test`):
  - `pacdesigner.canvaspane.projection.drawable_projection` and `pacdesigner.canvaspane.elements` delegate bounding box and placement calculations to `pacframework.rendering.layout` (`calculate_drawbox_rect`, `project_bottom_left_to_top_left`).
  - Assert that no ad-hoc sprite or drawbox placement math is re-implemented in canvaspane projection and element modules.
- [x] `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` checklist items are synchronized:
  - All items updated from `Type: Agent` to `Type: Test`, linking to concrete test functions.
- [x] All new compliance tests pass under `poetry run pytest tests/compliance/`.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Specification & Domain Alignment:**
  - [SPEC-DSN-PROJECT-IO](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-PROJECT-IO.md): `F-DSN-PROJECT-IO-002-C-003` (Scene YAML validates against `scene.schema.json`) and `F-DSN-PROJECT-IO-002-C-001` (Flow sequence coordinates `[x, y]`).
  - [SPEC-DSN-CANVAS](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md): Canvas projection isolation and layout calculation reuse.
  - [SPEC-DSN-COMMAND-UNDO](file:///c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-COMMAND-UNDO.md): State mutation dispatch through atomic undo commands.

- **Architecture & Scope Constraints:**
  - **Focus on Active Packages:** Compliance scans for `DES-ARC-002` (state decoupling) and `DES-ARC-004` (layout calculation reuse) target active packages:
    - `src/pacdesigner/canvaspane/` (view coordinator, panes, projection, drawing, elements)
    - `src/pacdesigner/inspector/` (property forms)
    - `src/pacdesigner/hierarchy/` (tree view and nodes)
    - `src/pacdesigner/app/` (shell, window, menus)
  - **Exclude Deprecated `canvas`:** The legacy `src/pacdesigner/canvas/` directory is scheduled for decommissioning and must be explicitly skipped in AST traversals to prevent false positives and test thrashing.

- **Detailed Test Structure & Signatures (`tests/compliance/architecture/test_designer_architecture_compliance.py`):**
  - **Class `TestDesignerArchitectureCompliance`:**
    - `test_designer_ui_never_mutates_scene_models_directly() -> None`
      - **Decorator:** `@pytest.mark.compliance("DES-ARC-002-C-01")`
      - **Verification Logic:** AST walker over active packages (`canvaspane`, `inspector`, `hierarchy`, `app`). Disallows direct attribute assignments or augmented reassignments (`ast.Assign`, `ast.AugAssign`) where the target object matches scene model types (`SceneModel`, `SceneryModel`, `WalkboxModel`, `HotspotModel`, `EntityModel`, `DrawingBaseModel`) or where the mutating method does not execute within `DocumentContext` or `QUndoCommand`.
    - `test_workspace_scene_yaml_files_validate_against_schema() -> None`
      - **Decorator:** `@pytest.mark.compliance("DES-ARC-003-C-01")`
      - **Verification Logic:** Loads `data/schemas/scene.schema.json` via `jsonschema.Draft202012Validator`. Scans all `.yaml` and `.json` scene files in `demo_game/assets/data/scenes/` and test asset folders, validating each document against the schema.
    - `test_canvaspane_delegates_layout_math_to_pacframework() -> None`
      - **Decorator:** `@pytest.mark.compliance("DES-ARC-004-C-01", "DES-ARC-004-C-02")`
      - **Verification Logic:** AST walker over `src/pacdesigner/canvaspane/projection/` and `src/pacdesigner/canvaspane/elements/`. Asserts that modules performing sprite, drawbox, or drop-shadow positioning import from `pacframework.rendering.layout` (`calculate_drawbox_rect`, `project_bottom_left_to_top_left`). Asserts absence of ad-hoc bounding-box calculation logic in element classes.

- **Marker Addition (`tests/compliance/document/test_yaml_coordinate_format.py`):**
  - Add `@pytest.mark.compliance("DES-ARC-003-C-02")` to existing test `test_yaml_coordinate_flow_format()`.

- **Target Files & Work Packages:**
  - **WP1: Compliance Test Implementations**
    - Tests: `tests/compliance/architecture/test_designer_architecture_compliance.py`, update marker in `tests/compliance/document/test_yaml_coordinate_format.py`
    - Gate: Targeted pytest (`poetry run pytest tests/compliance/architecture/test_designer_architecture_compliance.py tests/compliance/document/test_yaml_coordinate_format.py`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - **WP2: Guideline Documentation Synchronization**
    - Document: `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`
    - Verification: Full QA run (`poetry run python run_qa.py`) -> `git commit`

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` | Doc | 55 | +20 | Keep (<100 LOC) |
  | `tests/compliance/architecture/test_designer_architecture_compliance.py` | Test | 0 (New) | +160 | Keep (<250 LOC) |
  | `tests/compliance/document/test_yaml_coordinate_format.py` | Test | 52 | +5 | Keep (<100 LOC) |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
- [x] `tests/compliance/architecture/test_designer_architecture_compliance.py`: Implemented compliance tests for `DES-ARC-002-C-01` (state mutation decoupling), `DES-ARC-003-C-01` (scene schema validation), and `DES-ARC-004-C-01`/`C-02` (layout math delegation).
- [x] `tests/compliance/document/test_yaml_coordinate_format.py`: Added `@pytest.mark.compliance("DES-ARC-003-C-02")` marker.
- [x] `tests/compliance/architecture/test_designer_layer_isolation.py`: Consolidated marker `@pytest.mark.compliance("DES-ARC-001-C-01", "DES-ARC-001-C-02")`.
- [x] `docs/engineering/guidelines/architecture/designer_architecture_guideline.md`: Updated checklist from `Type: Agent` to `Type: Test` with concrete references.

### 3. Execution Log / Notes
- **WP1:** Implemented `TestDesignerArchitectureCompliance` in `test_designer_architecture_compliance.py` and updated marker in `test_yaml_coordinate_format.py` and `test_designer_layer_isolation.py`. Decomposed AST visitor helper `_find_scene_model_mutations` to comply with Ruff `too-many-nested-blocks` guardrail.
- **WP2:** Updated `designer_architecture_guideline.md` checklist items to `Type: Test` referencing the automated compliance tests. Verified preflight checks cleanly passed.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] Compliance Tests: `poetry run pytest tests/compliance/architecture/test_designer_architecture_compliance.py tests/compliance/document/test_yaml_coordinate_format.py`
- [x] Static Code Analysis: `poetry run python run_qa.py --preflight`
- [x] Monolithic Quality Gate: `poetry run python run_qa.py`

### 2. Compliance Check
- [x] All checklist items have valid compliance test decorators `@pytest.mark.compliance(...)`.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 10 user turns / 185 agent steps
- **Phases (Tools & Turns):** Prep: 57 tools (9 user turns) | Impl: 107 tools (1 user turns)
- **Orientation Overhead:** Impl Orient: 6 calls (before first code edit) | Prep Orient: 57 calls
- **Total Tool Invocations:** 164
- **Top Tools:** `view_file`: 79 (48.2%), `run_command`: 34 (20.7%), `replace_file_content`: 19 (11.6%), `schedule`: 13 (7.9%), `manage_task`: 9 (5.5%)
- **Code Churn:** +344 / -264 lines (Net: +80, Total: 608 across 7 files)
- **Read-to-Write Ratio:** 7.30 | **AST-to-View Ratio:** 0.04 | **Targeted Inspection Ratio:** 0.04

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md` (10 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md`
  - `qa_last_run.log` (8 views): `c:/ieu/projects/pointAndClick/build/qa_last_run.log`
  - `TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md`
  - `test_designer_architecture_compliance.py` (5 views): `c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_designer_architecture_compliance.py`
  - `test_designer_layer_isolation.py` (4 views): `c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_designer_layer_isolation.py`
  - `geometry.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/geometry.py`
  - `test_layers_cleanliness.py` (4 views): `c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers_cleanliness.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (10x on 'TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'qa_last_run.log'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'TASK-210-automate-designer-architecture-guidelines-and-compliance-checks.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'test_designer_architecture_compliance.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_designer_layer_isolation.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'geometry.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'test_layers_cleanliness.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Multiple failed commands detected (8 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (3 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (79 view_file calls) without consulting architectural indexes. Consult 'code_index.json' or 'test_index.json' first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Meta-Test Whitelist Integration:** When creating new architectural compliance test files under `tests/compliance/architecture/` that inspect repository-wide paths, proactively include the test file in `tests/compliance/architecture/test_layers_cleanliness.py` whitelist to prevent meta-test failure.
- **Pydantic Model Schema Validation:** When validating declarative scene files in automated compliance tests, deserializing directly via `SceneModel.model_validate(data)` gives comprehensive error diagnostics and exact location paths without relying on manually maintained JSON schema files.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-210-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
