---
id: TASK-143
title: Implement Visual Scene Editor Subsystem Architecture and Phase 1 MVP
type: task
status: in_progress
task_type: FEATURE_IMPLEMENTATION
description: Establish the dedicated pacframework.editor top-level package, architectural compliance rules and tests, subsystem documentation, and implement the Phase 1 MVP scene editor with viewport canvas, walkbox and hotspot gizmos, YAML serialization, and CLI command.
tags: [task, editor, scene-editor, arcade, gizmos, walkbox, hotspots, cli, compliance]
conversation_id: "86df883c-f0b9-4848-8276-4df0ec0368f3"
references:
  requirement: "docs/product/requirements/REQ-EDT-scene-editor-phase1.md"
  bug_report: null
  adr: null
---

# TASK-143: Implement Visual Scene Editor Subsystem Architecture and Phase 1 MVP

## metadata
- **Status:** VALIDATING
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [docs/product/requirements/REQ-EDT-scene-editor-phase1.md](../../../product/requirements/REQ-EDT-scene-editor-phase1.md)
  - Concept & Roadmap: [docs/IdeasGathering/scene_editor_and_sprite_creator_concept.md](../../../IdeasGathering/scene_editor_and_sprite_creator_concept.md)
  - Bug Report: None
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID (Preparation):** `c59c6433-9828-4b0f-a24c-23c3faee59bd`
  - **Conversation ID (Implementation):** `86df883c-f0b9-4848-8276-4df0ec0368f3`
  - **Preparation Logs Archive:** [TASK-143-preparation-logs.zip](../archive/TASK-143-preparation-logs.zip)
  - **Design & Thought Log:** [TASK-143-thoughts.md](../../../scratch/TASK-143-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-143-logs.zip](./TASK-143-logs.zip) (Created during archiving)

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
Introduce the authoring tools subsystem for PACFramework with a dedicated top-level package `src/pacframework/editor/`. Establish strict architectural isolation so that no existing engine packages (`core`, `presentation`, `rendering`, `testing`) or game projects depend on `editor`, while permitting `pacframework.cli` to launch the editor views. Deliver the Phase 1 MVP of the Visual Scene Editor featuring an Arcade-native viewport canvas, interactive walkbox and hotspot gizmos (with vertex drag-and-drop and polygon manipulation), robust YAML serialization adhering to 2D flow sequences (`[<x>, <y>]`), and the CLI command `pac editor scene <path>`.

### 2. Functional & Technical Acceptance Criteria
- [ ] Subsystem documentation `docs/product/architecture/subsystems/editor.md` is created and integrated into `docs/product/architecture/module_dependencies.md`.
- [ ] Layer architecture rules (e.g. `ARC-LAY-011` / `RULE-EDT-001`) are defined and tested via an automated compliance test ensuring no package outside `pacframework.cli` imports from `pacframework.editor`.
- [ ] Dedicated package structure `src/pacframework/editor/` (`views/`, `canvas/`, `canvas/gizmos/`, `canvas/overlays/`, `canvas/interaction/`, `ui/`, `state/`) is created with clear dependency directions.
- [ ] `pac editor scene <scene_path>` CLI command launches a dedicated Arcade window (`PAC Scene Editor - <Scene ID>`) displaying the scene background, foreground, walkbox polygon, and hotspot polygons.
- [ ] Interactive `WalkboxGizmo` renders walkbox vertices as clickable/draggable handles, permitting moving vertices and adding/removing points.
- [ ] Interactive `HotspotGizmo` renders hotspot polygons and bounding boxes with selection highlights and vertex/edge movement.
- [ ] `YAMLSerializer` loads and saves scene YAML files without loss of structural attributes, preserving compact flow formatting `[<x>, <y>]` for all coordinates.
- [ ] All code passes `poetry run python run_qa.py` with >90% test coverage and zero linting/typing errors.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### A. Architecture & Isolation Rules
- **Package:** `src/pacframework/editor/`
- **Isolation Constraint (RULE-EDT-001):** AST-based check in `tests/compliance/architecture/test_layers_dependencies.py` scanning all files in `src/pacframework/core/`, `src/pacframework/presentation/`, `src/pacframework/rendering/`, `src/pacframework/testing/`, and `demo_game/` to assert that none import from `pacframework.editor`.
- **Subpackage Dependencies:**
  - `views/` may import `canvas/`, `ui/`, `state/`, and framework core/rendering.
  - `canvas/` may import `state/` and framework core/rendering; must NOT import `ui/` or `views/`.
  - `ui/` may import `state/` and framework core; must NOT import `views/`.
  - `state/` contains domain models and serializers; must NOT import `ui/`, `canvas/`, or `views/`.

#### B. Component & Class Layout
- `pacframework.editor.state.editor_context.EditorContext`: Holds active `SceneModel`, selected element ID, selection type (walkbox vertex, hotspot, entrance), dirty state, and viewport camera state.
- `pacframework.editor.state.yaml_serializer.YAMLSerializer`: Reads and writes YAML files ensuring compliant flow coordinates.
- `pacframework.editor.canvas.viewport_camera.EditorCamera`: Manages pan (middle-click / space-drag), zoom (mouse wheel), and world-to-screen / screen-to-world coordinate transformations.
- `pacframework.editor.canvas.gizmos.base_gizmo.BaseGizmo`: Protocol/Base for interactive renderers and hit-testers.
- `pacframework.editor.canvas.gizmos.walkbox_gizmo.WalkboxGizmo`: Visualizes walkbox polygon and renders vertex handles.
- `pacframework.editor.canvas.gizmos.hotspot_gizmo.HotspotGizmo`: Visualizes hotspot polygons and names.
- `pacframework.editor.views.scene_editor_view.SceneEditorView`: Top-level `arcade.View` combining `EditorCamera`, gizmo rendering, mouse/keyboard dispatching, and status display.
- `pacframework.cli.commands.editor.editor_group`: Click group `pac editor` with subcommands `scene` and placeholder `sprite`.

#### C. Work Packages (Sequential Breakdown)

- **WP1: Subsystem Documentation, Guidelines & Architectural Compliance**
  - Targets:
    - `docs/product/architecture/subsystems/editor.md`
    - `docs/product/architecture/module_dependencies.md`
    - `tests/compliance/architecture/test_layers_dependencies.py` (Add `test_editor_layer_isolation`)

- **WP2: Core Editor State & YAML Serialization**
  - Targets:
    - `src/pacframework/editor/__init__.py`
    - `src/pacframework/editor/state/__init__.py`
    - `src/pacframework/editor/state/editor_context.py`
    - `src/pacframework/editor/state/yaml_serializer.py`
    - `tests/functional/unit/editor/test_yaml_serializer.py`
    - `tests/functional/unit/editor/test_editor_context.py`

- **WP3: Viewport Camera, Gizmos & Canvas Interaction**
  - Targets:
    - `src/pacframework/editor/canvas/__init__.py`
    - `src/pacframework/editor/canvas/viewport_camera.py`
    - `src/pacframework/editor/canvas/gizmos/base_gizmo.py`
    - `src/pacframework/editor/canvas/gizmos/walkbox_gizmo.py`
    - `src/pacframework/editor/canvas/gizmos/hotspot_gizmo.py`
    - `src/pacframework/editor/canvas/overlays/grid_overlay.py`
    - `tests/functional/unit/editor/test_viewport_camera.py`
    - `tests/functional/unit/editor/test_walkbox_gizmo.py`
    - `tests/functional/unit/editor/test_hotspot_gizmo.py`

- **WP4: Scene Editor View, CLI Integration & End-to-End Verification**
  - Targets:
    - `src/pacframework/editor/views/__init__.py`
    - `src/pacframework/editor/views/scene_editor_view.py`
    - `src/pacframework/cli/commands/editor.py`
    - `src/pacframework/cli/main.py`
    - `tests/functional/unit/editor/test_scene_editor_view.py`
    - `tests/functional/unit/cli/test_editor_command.py`
    - Verification: `poetry run python run_qa.py`

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Editor Subsystem & State**
  - [NEW] `src/pacframework/editor/__init__.py`
  - [NEW] `src/pacframework/editor/state/__init__.py`
  - [NEW] `src/pacframework/editor/state/editor_context.py`
  - [NEW] `src/pacframework/editor/state/yaml_serializer.py`
- [x] **Component: Canvas & Gizmos**
  - [NEW] `src/pacframework/editor/canvas/__init__.py`
  - [NEW] `src/pacframework/editor/canvas/viewport_camera.py`
  - [NEW] `src/pacframework/editor/canvas/gizmos/base_gizmo.py`
  - [NEW] `src/pacframework/editor/canvas/gizmos/walkbox_gizmo.py`
  - [NEW] `src/pacframework/editor/canvas/gizmos/hotspot_gizmo.py`
  - [NEW] `src/pacframework/editor/canvas/overlays/grid_overlay.py`
- [x] **Component: Views & CLI**
  - [NEW] `src/pacframework/editor/views/__init__.py`
  - [NEW] `src/pacframework/editor/views/scene_editor_view.py`
  - [NEW] `src/pacframework/cli/commands/editor.py`
  - [MODIFY] `src/pacframework/cli/main.py`
- [x] **Component: Architecture Documentation**
  - [NEW] `docs/product/architecture/subsystems/editor.md`
  - [MODIFY] `docs/product/architecture/module_dependencies.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Compliance Tests**
  - [MODIFY] `tests/compliance/architecture/test_layers_dependencies.py`
  - [MODIFY] `tests/compliance/code/test_keyword_only_calls.py`
  - [MODIFY] `tests/compliance/document/test_docs_frontmatter_compliance.py`
  - [MODIFY] `tests/compliance/document/test_language_policy.py`
- [x] **Unit & Integration Tests (Strictly Mirrored)**
  - [x] [NEW] `tests/functional/unit/pacframework/editor/state/test_yaml_serializer.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/state/test_editor_context.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/canvas/test_viewport_camera.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/canvas/gizmos/test_base_gizmo.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/canvas/gizmos/test_walkbox_gizmo.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/canvas/gizmos/test_hotspot_gizmo.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/canvas/overlays/test_grid_overlay.py`
  - [x] [NEW] `tests/functional/unit/pacframework/editor/views/test_scene_editor_view.py`
  - [x] [NEW] `tests/functional/unit/pacframework/cli/commands/test_editor.py`

### 3. Execution Log / Notes
- **WP1 Completed:**
  - Created subsystem architecture specification [editor.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/editor.md).
  - Synchronized [module_dependencies.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_dependencies.md) with `EditorMod` (`pacframework.editor`).
  - Added guideline rule `ARC-LAY-015` (Editor Subsystem Isolation) to [layers_module_guideline.md](file:///c:/ieu/projects/pointAndClick/docs/engineering/guidelines/architecture/layers_module_guideline.md).
  - Implemented automated compliance test `test_editor_layer_isolation` in [test_layers_dependencies.py](file:///c:/ieu/projects/pointAndClick/tests/compliance/architecture/test_layers_dependencies.py) verifying zero runtime engine or game layer imports from `pacframework.editor`.
- **WP2 Completed:**
  - Initialized [pacframework.editor](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/__init__.py) and [pacframework.editor.state](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/state/__init__.py).
  - Implemented [YAMLSerializer](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/state/yaml_serializer.py) with custom PyYAML `FlowSequence` representer preserving compact 2D flow sequences (`[<x>, <y>]`) and zero multi-line block lists.
  - Implemented [EditorContext](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/state/editor_context.py) with scene mutation, selection tracking, dirty flags, and walkbox/hotspot vertex operations.
  - Added full unit test suites in [test_yaml_serializer.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/editor/state/test_yaml_serializer.py) and [test_editor_context.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/editor/state/test_editor_context.py).
  - Verified with `DOC-AST-003` compliance check and `run_qa.py --preflight` (Ruff formatting/linting and Pyright typechecks all pass).
- **WP3 & WP4 Completed:**
  - Implemented 2D viewport camera with pan, zoom at cursor, and world <-> screen projection in [viewport_camera.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/canvas/viewport_camera.py).
  - Implemented interactive walkbox and hotspot gizmos with vertex handle dragging and body hit testing in [walkbox_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/canvas/gizmos/walkbox_gizmo.py) and [hotspot_gizmo.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/canvas/gizmos/hotspot_gizmo.py).
  - Implemented grid overlay with axis highlighting in [grid_overlay.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/canvas/overlays/grid_overlay.py).
  - Implemented interactive Arcade editor view in [scene_editor_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/editor/views/scene_editor_view.py) supporting panning, dragging, keyboard shortcuts (Ctrl+S, Delete, G, R), and coordinate status HUD.
  - Implemented CLI subcommand `pac editor scene [-p/--path <path>]` in [editor.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/cli/commands/editor.py) and registered in [main.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/cli/main.py).
  - Added full mirrored unit test suites under `tests/functional/unit/pacframework/editor/` and `tests/functional/unit/pacframework/cli/commands/`.
  - Executed full QA gate (`run_qa.py`): 100% pass across Ruff, Pyright, Functional, Compliance, and Coverage.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacframework/editor/`
- [x] **Compliance Tests:** `poetry run pytest tests/compliance/`
- [x] **Static Code Analysis (Full Suite):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (no upstream import of `pacframework.editor`).
- [x] Test coverage meets framework threshold (>90%).

### 3. Test & Verification Output
```
========================================================================
  Point & Click Adventure — FULL QA CHECK
========================================================================
========================================================================
  SUMMARY (70.33s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Functional (Framework)
  [PASS]  Pytest Compliance (Framework)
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

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-143-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
