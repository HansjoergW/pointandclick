---
id: TASK-210
title: automate-designer-architecture-guidelines-and-compliance-checks
type: task
status: ready_to_implement
task_type: HARNESS_OPTIMIZATION
description: "Task TASK-210: Convert Agent-only checklist items in designer_architecture_guideline.md to automated compliance tests."
tags: [task, harness_optimization, compliance, pacdesigner, guidelines, ast]
---

# TASK-210: Automate Designer Architecture Guidelines and Compliance Checks

## metadata
- **Status:** READY_TO_IMPLEMENT
- **Task Type:** HARNESS_OPTIMIZATION
- **References:**
  - Active Guidelines: [docs/engineering/guidelines/architecture/designer_architecture_guideline.md](../../guidelines/architecture/designer_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `162f74cb-0baf-492d-85c2-aeed51540dd8`
  - **Implementation Conversation ID:** None
  - **Retrospective Conversation ID:** None
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: None
    - Implementation Logs: None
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
- [ ] Layer isolation rule `DES-ARC-001` is consolidated:
  - Merge redundant manual item `DES-ARC-001-C-01` into `DES-ARC-001-C-02` (verified by `tests/compliance/architecture/test_designer_layer_isolation.py::test_pacframework_never_imports_pacdesigner`).
  - Keep `DES-ARC-001-C-03` for verifying `canvaspane` never imports deprecated `pacdesigner.canvas`.
- [ ] State decoupling rule `DES-ARC-002` is tested via AST (`DES-ARC-002-C-01` -> `Type: Test`):
  - UI components in active `src/pacdesigner/` packages (`canvaspane`, `inspector`, `hierarchy`, `app`, excluding deprecated `canvas`) do not directly mutate scene models (`SceneModel`, `SceneryModel`, `WalkboxModel`, `HotspotModel`, etc.) without routing via `DocumentContext` or `QUndoCommand`.
- [ ] Flow coordinates persistence rule `DES-ARC-003` is automated (`Type: Test`):
  - `DES-ARC-003-C-01`: Add automated compliance test validating all workspace scene YAML/JSON files against `data/schemas/scene.schema.json`.
  - `DES-ARC-003-C-02`: Officially link/alias to existing flow format test `tests/compliance/document/test_yaml_coordinate_format.py` (decorated with `@pytest.mark.compliance("DES-ARC-003-C-02")` alongside `DOC-AST-003-C-01`).
- [ ] Framework layout reuse rule `DES-ARC-004` is tested via AST (`DES-ARC-004-C-01` & `DES-ARC-004-C-02` -> `Type: Test`):
  - `pacdesigner.canvaspane.projection.drawable_projection` and `pacdesigner.canvaspane.elements` delegate bounding box and placement calculations to `pacframework.rendering.layout` (`calculate_drawbox_rect`, `project_bottom_left_to_top_left`).
  - Assert that no ad-hoc sprite or drawbox placement math is re-implemented in canvaspane projection and element modules.
- [ ] `docs/engineering/guidelines/architecture/designer_architecture_guideline.md` checklist items are synchronized:
  - All items updated from `Type: Agent` to `Type: Test`, linking to concrete test functions.
- [ ] All new compliance tests pass under `poetry run pytest tests/compliance/`.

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
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked [Guidelines](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/).

### 2. Implementation Checklist & Files Changed
*(To be populated during implementation)*

### 3. Execution Log / Notes
*(To be populated during implementation)*

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] Compliance Tests: `poetry run pytest tests/compliance/architecture/test_designer_architecture_compliance.py tests/compliance/document/test_yaml_coordinate_format.py`
- [ ] Static Code Analysis: `poetry run python run_qa.py --preflight`
- [ ] Monolithic Quality Gate: `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] All checklist items have valid compliance test decorators `@pytest.mark.compliance(...)`.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **Turns & Steps:** TBD
- **Tool Distribution:** TBD
- **Code Churn:** TBD

### 2. File Inspection Hotspots & Friction Loops
- **Hotspots:** TBD
- **Inspection Loops:** TBD

### 3. Detected Recurrences & Lessons Evaluated
- TBD

### 4. Actionable Lessons Learned for Repository
- None

---

## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-210-logs.zip`.
- [ ] Update the `Execution Logs Archive` link.
- [ ] Commit the completed task markdown file and the zipped logs archive.
