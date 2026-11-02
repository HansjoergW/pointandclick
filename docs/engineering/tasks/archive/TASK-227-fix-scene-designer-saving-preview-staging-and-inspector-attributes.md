---
id: TASK-227
title: fix-scene-designer-saving-preview-staging-and-inspector-attributes
type: task
status: COMPLETED
task_type: BUG_FIX
description: "Task TASK-227: Fix Scene Designer scene serialization data loss, preview runner staged scene loading, and missing inspector properties."
tags: [task, bug_fix, designer, scene_io, preview, inspector, drawings, movement]
---

# TASK-227: Fix Scene Designer Saving, Preview Staging, and Inspector Attributes

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [DSN-PROJECT-IO](../../../product/specs/dsn/DSN-PROJECT-IO.md), [DSN-CANVAS](../../../product/specs/dsn/DSN-CANVAS.md)
  - Bug Report: User report on scene saving losing drawing properties, preview not running staged file, and missing inspector parameters
  - ADR (Architecture Decision Record): None
  - Active Guidelines: [python_guideline.md](../../guidelines/code/python_guideline.md), [python_pyside6_guideline.md](../../guidelines/code/python_pyside6_guideline.md)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `5ddfda9b-5f5e-4607-b3f8-164699804202`
  - **Implementation Conversation ID:** `5ddfda9b-5f5e-4607-b3f8-164699804202`
  - **Retrospective Conversation ID:** `5ddfda9b-5f5e-4607-b3f8-164699804202`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-227-preparation-logs.zip](./TASK-227-preparation-logs.zip)
    - Implementation Logs: [TASK-227-logs.zip](./TASK-227-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-227-retro-logs.zip](./TASK-227-retro-logs.zip) (Optional)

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
Fix three interconnected bugs in the Scene Designer:
1. **Scene Saving Data Loss:** When saving scenes, `SceneIO.scene_to_dict()` calls `scene.model_dump()`, which dumps `SceneryModel.drawings` typed as `DrawingBaseModel` (the base class), stripping all polymorphic drawing subclass fields (`type`, `image`, `scale`, `speed`, `movement`, `draw_shadow`, `render_y_offset`). As a result, character movement and drawing settings (such as the `old_man` patrol configuration) are stripped on save.
2. **Preview Runner Ignoring Staged Scenes:** `PreviewActionsCoordinator` stages dirty scenes to `.pac/staged_scenes/<id>.staged.yaml` and passes `scene_file_path`, but `SubprocessPreviewRunner` and `pacframework.cli.commands.preview.preview_cmd` do not pass or accept `--scene-file`, only taking `--scene <id>` and loading the original on-disk scene file from the game project.
3. **Missing Inspector Parameters:** Key entity attributes in `scene.yaml` (e.g. `fps`, `action`, `position` on stationary movements, and general drawing/movement parameters) are missing corresponding input controls and two-way bindings in property inspectors.

### 1.1 Comparative Gap Analysis: `room_street.yaml` vs. Inspector Coverage

The following audit compares all fields present in the reference scene [room_street.yaml](file:///demo_game/assets/data/scenes/room_street.yaml) with the current GUI controls in `pacdesigner` inspectors:

| Subsystem / Element | Field in `room_street.yaml` | Example Value | Supported in Inspector? | Current Status & Inspector Location |
| :--- | :--- | :--- | :---: | :--- |
| **Drawing (General)** | `id` | `"old_man"`, `"chimney_smoke_1"` | ✅ Yes | Displayed read-only (`DrawingInspector`) |
| | `type` | `"animated_sprite"`, `"static_img_object"` | ✅ Yes | Displayed read-only (`DrawingInspector`) |
| | `image` | `"assets/sprites/old_man/old_man.yaml"` | ✅ Yes | Editable with Asset Picker (`DrawingVisualSection`) |
| | `scale` | `1.5`, `0.7` | ❌ **No** | Missing numeric spinbox in `DrawingVisualSection` |
| | `speed` | `50.0`, `60.0` | ❌ **No** | Missing numeric spinbox in `DrawingVisualSection` |
| | `ground_offset` | `-10`, `0` | ✅ Yes | Editable spinbox (`DrawingVisualSection`) |
| | `draw_shadow` | `false`, `true` | ❌ **No** | Missing checkbox in `DrawingVisualSection` |
| | `visible_if` | `"!has_gem_ring"` | ❌ **No** | Missing condition / flag expression line edit |
| | `drawbox` | `[x1, y1, x2, y2]` | ✅ Yes | Editable for static drawings (`DrawingVisualSection`) |
| | `perspective_scaling` | `{y_near: 60, scale_near: 0.3, ...}` | ❌ **No** | Only supported on Player, missing on entity drawings |
| **Movement: Patrol** | `movement.type` | `"patrol"` | ✅ Yes | Type tag selector / creator |
| | `movement.waypoints` | `[[390, 80], [230, 80]]` | ✅ Yes | Editable coordinate table (`PatrolMovementSection`) |
| | `movement.mode` | `"pingpong"`, `"loop"` | ⚠️ **Partial** | Dropdown exists, but does not emit undoable command / mark dirty |
| **Movement: Ellipse** | `movement.type` | `"ellipse"` | ✅ Yes | Type tag selector / creator |
| | `movement.center` | `[260, 65]` | ✅ Yes | Editable X/Y spinboxes (`EllipseMovementSection`) |
| | `movement.radius_x` / `radius_y` | `70`, `25` | ✅ Yes | Editable radius spinboxes (`EllipseMovementSection`) |
| | `movement.speed` | `1.2` | ✅ Yes | Editable angular speed (`EllipseMovementSection`) |
| **Movement: Stationary** | `movement.type` | `"stationary"` | ❌ **No** | No inspector widget registered in `MovementInspectorRegistry` |
| | `movement.position` | `[275, 310]` | ❌ **No** | Missing position X/Y spinbox |
| | `movement.action` | `"loop"` | ❌ **No** | Missing action name edit / combo box |
| | `movement.fps` | `4`, `6` | ❌ **No** | Missing animation frame-rate spinbox |
| **Embedded Hotspot** | `hotspot.name` | `"scene.street.hotspot.old_man.name"` | ✅ Yes | Editable line edit (`EmbeddedHotspotSection`) |
| | `hotspot.walk_to` | `[x, y]` | ✅ Yes | Editable X/Y spinboxes (`EmbeddedHotspotSection`) |
| | `hotspot.actions` | `{look: "...", talk: "...", use: "..."}` | ❌ **No** | Missing action verb mapping table in embedded hotspot section |
| | `hotspot.visible_if` | `"!has_gem_ring"` | ❌ **No** | Missing visibility condition edit in embedded hotspot section |
| **Standalone Hotspots** | `id`, `name`, `walk_to`, `polygon` | `"door_hotel"`, polygon vertices | ✅ Yes | Editable in `HotspotInspector` and `PolygonDetailWidget` |
| | `actions` | `{look: "...", walk: "..."}` | ❌ **No** | Missing action verb mapping table in standalone hotspot inspector |
| | `visible_if` | `"!has_key"` | ❌ **No** | Missing visibility condition edit |
| **Audio** | `audio.music` | `{track: "...", volume: 0.8}` | ✅ Yes | Fully editable in `AudioInspector` |
| | `audio.ambience` | `{track: "...", volume: 0.5}` | ✅ Yes | Fully editable in `AudioInspector` |
| **Player** | `player.start_point` | `[100, 75]` | ✅ Yes | Fully editable in `PlayerInspector` |
| | `player.initial_action` | `"wait"` | ✅ Yes | Fully editable in `PlayerInspector` |
| | `player.perspective_scaling` | `{y_near: ..., scale_near: ...}` | ✅ Yes | Fully editable in `PlayerInspector` |
| | `player.walkbox` | polygon vertices | ✅ Yes | Editable via canvas tool & `WalkboxInspector` |
| | `player.entrances` | `{"default": [100, 75], ...}` | ✅ Yes | Fully editable in `EntrancesInspector` |
| **Cutscenes** | `cutscenes` | `{"pickup_ring": [...], ...}` | ❌ **No** | Handled purely in code/YAML; no cutscene graph editor in Designer |

### 2. Functional & Technical Acceptance Criteria
- [ ] **Polymorphic Drawing Serialization:** Saving a scene preserves all attributes of concrete drawing models (`AnimatedSpriteDrawingModel`, `MovingImageDrawingModel`, `StaticImageDrawingModel`), including `movement` configurations (`patrol`, `ellipse`, `stationary` with waypoints, modes, radii, centers, fps, actions).
- [ ] **Scene Round-Trip Integrity:** Opening a scene (such as `room_street.yaml`), saving it, or reloading it preserves all drawing, entity, and movement settings identically without data loss.
- [ ] **Preview Runner Uses Staged File:** When launching preview from `pacdesigner`, if a staged scene path is provided, the preview CLI receives `--scene-file <path>` and boots the preview window directly using the staged scene model and assets, so in-memory changes are immediately testable in preview.
- [ ] **Inspector Parameter Completeness:**
  - Stationary movement sections display and edit `position` (x, y), `action`, and `fps`.
  - Drawing visual attributes (`scale`, `speed`, `draw_shadow`) are exposed in `DrawingVisualSection` for animated sprites / moving images.
  - Patrol movement mode and waypoints changes trigger document dirty status and are committed via reversible undo/redo commands.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes & Serialization:**
  - In `SceneIO.scene_to_dict(scene=scene)`: `data = scene.model_dump(exclude_none=True, by_alias=True)`. Because `scene.scenery.drawings` is typed as `list[DrawingModel]` where `DrawingModel` is an `Annotated[DrawingBaseModel, ...]`, Pydantic's root dump slices subclass fields. To preserve all polymorphic fields, `SceneIO.scene_to_dict` will explicitly dump each drawing individually via `[d.model_dump(exclude_none=True, by_alias=True) for d in scene.scenery.drawings]`.
- **CLI & Preview Runner Changes:**
  - `pacframework.cli.commands.preview.preview_cmd`: Add `--scene-file` (`click.Path(exists=True, dir_okay=False, path_type=Path)`) optional parameter.
  - `pacframework.presentation.preview_bootstrap.launch_preview_window`: Support `scene_file: Path | None = None`. If provided, load the scene directly via `SceneIO.load_scene(path=scene_file)` instead of loading through game assets loader.
  - `SubprocessPreviewRunner.launch`: Forward `--scene-file <config.scene_file_path>` when set.
- **Inspector Enhancements:**
  - Create `src/pacdesigner/inspector/movement/stationary_section.py` with `StationaryMovementSection` exposing:
    - `position` (X, Y spinboxes)
    - `action` (QLineEdit)
    - `fps` (QDoubleSpinBox)
  - Register `"stationary"` in `MovementInspectorRegistry.register_defaults()` in `src/pacdesigner/inspector/movement/registry.py`.
  - Expand `DrawingVisualSection` to include `scale` (QDoubleSpinBox), `speed` (QDoubleSpinBox), and `draw_shadow` (QCheckBox) for animated sprite and moving drawings.
  - Add `ModifyPatrolModeCommand` to `src/pacdesigner/commands/movement_commands.py` and hook it to `PatrolMovementSection._on_mode_changed` to ensure changes are tracked in the undo stack and mark document dirty.

- **Target Files & Work Packages:**
  - **WP1: Polymorphic Scene Serialization & Round-Trip Persistence**
    - Source: `src/pacdesigner/state/scene_io.py`, `src/pacdesigner/commands/movement_commands.py`
    - Tests: `tests/functional/unit/pacdesigner/state/test_scene_io.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP2: Preview Runner Staged Scene Execution**
    - Source: `src/pacframework/cli/commands/preview.py`, `src/pacdesigner/preview/subprocess_runner.py`, `src/pacframework/presentation/preview_bootstrap.py`
    - Tests: `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py`, `tests/functional/unit/pacframework/cli/commands/test_preview.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP3: Inspector Parameter Completeness (Stationary Movement, Visual Props & Patrol Mode)**
    - Source: `src/pacdesigner/inspector/movement/stationary_section.py`, `src/pacdesigner/inspector/movement/registry.py`, `src/pacdesigner/inspector/movement/patrol_section.py`, `src/pacdesigner/inspector/drawing_visual_section.py`
    - Tests: `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`
  - **WP4: Full Quality Gate & Verification**
    - Verification: `poetry run python run_qa.py`

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
  | :--- | :--- | :--- | :--- | :--- |
  | `src/pacdesigner/state/scene_io.py` | Source | 170 | +15 | Keep (well below 400 LOC ceiling) |
  | `src/pacframework/cli/commands/preview.py` | Source | 75 | +10 | Keep |
  | `src/pacdesigner/preview/subprocess_runner.py` | Source | 111 | +10 | Keep |
  | `src/pacframework/presentation/preview_bootstrap.py` | Source | 120 | +15 | Keep |
  | `src/pacdesigner/inspector/movement/stationary_section.py` | Source | 0 (New) | ~110 | Keep (modular new file) |
  | `src/pacdesigner/inspector/movement/registry.py` | Source | 60 | +5 | Keep |
  | `src/pacdesigner/inspector/movement/patrol_section.py` | Source | 159 | +15 | Keep |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 166 | +25 | Keep (well below 400 LOC ceiling) |
  | `tests/functional/unit/pacdesigner/state/test_scene_io.py` | Test | 26 | +40 | Keep |
  | `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py` | Test | 61 | +25 | Keep |
  | `tests/functional/unit/pacframework/cli/commands/test_preview.py` | Test | 50 | +20 | Keep |
  | `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py` | Test | 108 | +30 | Keep |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: SceneIO & Persistence**
  - [MODIFY] `src/pacdesigner/state/scene_io.py`
  - [MODIFY] `src/pacdesigner/commands/movement_commands.py`
  - [MODIFY] `src/pacdesigner/commands/__init__.py`
  - [MODIFY] `src/pacdesigner/state/drawing_mutator.py`
  - [MODIFY] `src/pacdesigner/state/document_context.py`
- [x] **Component: Preview Runner & CLI**
  - [MODIFY] `src/pacframework/cli/commands/preview.py`
  - [MODIFY] `src/pacdesigner/preview/subprocess_runner.py`
  - [MODIFY] `src/pacframework/presentation/preview_bootstrap.py`
  - [MODIFY] `src/pacframework/core/json/loader.py`
  - [MODIFY] `src/pacframework/core/scene/scene_manager.py`
- [x] **Component: Inspector Sections**
  - [NEW] `src/pacdesigner/inspector/movement/stationary_section.py`
  - [MODIFY] `src/pacdesigner/inspector/movement/registry.py`
  - [MODIFY] `src/pacdesigner/inspector/movement/patrol_section.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_inspector.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacdesigner/state/test_scene_io.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/commands/test_movement_commands.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/preview/test_subprocess_runner.py`
  - [MODIFY] `tests/functional/unit/pacframework/cli/commands/test_preview.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/movement/test_registry.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/test_preview_bootstrap.py`

### 3. Execution Log / Notes
- **WP1:** Fixed polymorphic slicing in `SceneIO.scene_to_dict()` by explicitly dumping each drawing via `[d.model_dump(exclude_none=True, by_alias=True) for d in scene.scenery.drawings]`. Added `ModifyPatrolModeCommand` to track patrol mode changes in undo stack.
- **WP2:** Added `--scene-file` option to `pacframework.cli.commands.preview.preview_cmd`, updated `SceneManager.load_scene_from_file`, and configured `create_preview_environment` to load staged scene YAML directly.
- **WP3:** Created `StationaryMovementSection` (`position`, `action`, `fps`) with discrete `ModifyStationaryMovementCommand`, registered in `MovementInspectorRegistry`. Added `scale`, `speed`, and `draw_shadow` controls to `DrawingVisualSection` and hooked into `DrawingMutator` and `DrawingInspector`.
- **WP4:** Added `test_preview_environment_with_explicit_scene_file` to bring `preview_bootstrap.py` to 85% coverage and updated docstring audit cache and test codebase index. Full QA passed 100%.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).

### 3. Test & Verification Output
```bash
========================================================================
  Point & Click Adventure - FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (139.73s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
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
  Full log saved to: C:\ieu\projects\pointAndClick\build\qa_last_run.log
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 17 user turns / 502 agent steps
- **Phases (Tools & Turns):** Prep: 129 tools (7 user turns) | Impl: 353 tools (10 user turns)
- **Orientation Overhead:** Impl Orient: 17 calls (before first code edit) | Prep Orient: 129 calls
- **Total Tool Invocations:** 482
- **Top Tools:** `run_command`: 394 (81.7%), `edit_file`: 48 (10.0%), `read_file`: 24 (5.0%), `write_file`: 16 (3.3%)
- **Code Churn:** +1628 / -716 lines (Net: +912, Total: 2344 across 29 files)
- **Read-to-Write Ratio:** 0.70 | **AST-to-View Ratio:** 6.75 | **Targeted Inspection Ratio:** 6.75

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-227-fix-scene-designer-saving-preview-staging-and-inspector-attributes.md` (6 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-227-fix-scene-designer-saving-preview-staging-and-inspector-attributes.md`
  - `task_template.md` (5 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/task_template.md`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (6x on 'TASK-227-fix-scene-designer-saving-preview-staging-and-inspector-attributes.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'task_template.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (17 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (16 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (24 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **Immediate Production Edits on Known Hypotheses (Anti-Scratch Drift):** When a bug's root cause and failure mechanism have been identified with high confidence (e.g. suppressed scene transition event), apply the minimal targeted fix directly to the target framework file and verify with existing pytest unit tests, rather than authoring ad-hoc scratch reproduction scripts that risk syntax/argument drift and unnecessary turn delays.


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-227-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

