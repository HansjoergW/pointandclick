---
id: TASK-225
title: "Scene Designer Property Inspectors, Asset Pickers, and Drawing Component Lifecycle"
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Implement specialized environment, player, and entrances inspectors, scoped visual/audio asset pickers with previews, a unified extensible drawing component inspector with focus anchors, dynamic component lifecycle, and comprehensive E2E tests."
tags: [designer, inspector, asset_picker, audio_preview, drawings, components, entrances, perspective_scaling, e2e]
---

# TASK-225: Scene Designer Property Inspectors, Asset Pickers, and Drawing Component Lifecycle

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Requirement: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md)
  - Architecture: [scene_designer_inspector.md](../../../product/architecture/subsystems/scene_designer_inspector.md)
  - SpecSession: [SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md](../../specs/archive/SPEC-SESSION-010-designer-inspector-widgets-and-behaviors.md)
  - E2E Use Case: [UC-DSN-003-property-inspector-editing-and-component-lifecycle.md](../../../product/usecases/UC-DSN-003-property-inspector-editing-and-component-lifecycle.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../../engineering/guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `139d8f29-3353-447f-a7d9-d426b20a2cc5`
  - **Elaboration Conversation ID:** `139d8f29-3353-447f-a7d9-d426b20a2cc5`
  - **Implementation Conversation ID:** `139d8f29-3353-447f-a7d9-d426b20a2cc5`
  - **Retrospective Conversation ID:** `139d8f29-3353-447f-a7d9-d426b20a2cc5`
  - **Design & Thought Log:** None
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-225-preparation-logs.zip](./TASK-225-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-225-logs.zip](./TASK-225-logs.zip)
    - Retrospective Logs: [TASK-225-retro-logs.zip](./TASK-225-retro-logs.zip)

## Mandatory Task Guardrails (Non-Negotiable)
- No Defensive hasattr/getattr Fallbacks: Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- No Backwards Compatibility / Legacy Shims: Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- Canonical Attribute Access: Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- Semantic Symbol Refactoring: Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- Zero Positional Arguments Policy: Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- Strict 3-Stage Orientation Funnel (Module-Map -> AST -> Targeted View):
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or execute `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py map [package]` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation:** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites strictly via `inspect_ast.py` or indices (`code_index.json`, `test_index.json`).
  3. **Targeted View Only:** Exploratory full-file reads on Python source files (>200 lines) and raw index files are strictly prohibited.
- Strict Ubiquitous Language: Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- Test-First & QA Gate: All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a fully comprehensive, extensible Property Inspector system for the Scene Designer that covers all scene configuration aspects: scoped asset pickers with thumbnail previews and audio auditioning, dedicated environment and player/entrances inspectors, a unified composite drawing inspector with focus anchors, dynamic component attachment/detachment, and an automated E2E test suite validating the workflow end-to-end according to `SPEC-SESSION-010`, `DSN-INSPECTOR`, `DSN-HIERARCHY`, and `UC-DSN-003`.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC-1 (Scoped Asset Pickers):** Scoped image asset dialog restricted to relative paths under project assets (`assets/backgrounds/`, `assets/objects/`, `assets/sprites/`) displaying thumbnail previews and image dimensions; audio picker restricted to `assets/audio/` with an interactive play/stop audition preview button powered by PySide6 `QMediaPlayer` (`F-DSN-INSPECTOR-007`).
- [ ] **AC-2 (Environment & Audio Inspectors):** Selecting `Environment -> Background` or `Foreground` in tree mounts `EnvironmentInspector` displaying relative path, image dimensions, and asset picker; selecting `Audio` displays independent `music` and `ambience` sections with volume sliders (0.0-1.0), loop checkboxes, and fade spinboxes (`F-DSN-INSPECTOR-008`).
- [ ] **AC-3 (Player & Entrances Inspectors):** Selecting `Player & Navigation -> Player` displays numeric start point spinners ($X, Y$) and perspective scaling controls; selecting `Entrances` displays an interactive table widget to add, edit, or delete scene transition entrances (`F-DSN-INSPECTOR-009`).
- [ ] **AC-4 (Unified Drawing Inspector & Focus Anchor):** Selecting a drawing parent node or any of its component subnodes (`Visual`, `Movement`, `Hotspot`, `Obstacle`) displays the complete entity card stack; clicking a subnode auto-scrolls to and accents the corresponding section without reloading the inspector form (`F-DSN-INSPECTOR-004`).
- [ ] **AC-5 (Static Image Drawbox Controls):** Static image drawings expose responsive double spinners for `drawbox` ($X_1, Y_1, X_2, Y_2$) with auto-aspect calculation and canvas gizmo synchronization (`F-DSN-INSPECTOR-004-C-006`).
- [ ] **AC-6 (Dynamic Component Lifecycle):** Drawing inspector provides explicit `[+ Add Component]` and removal actions to attach or detach movement strategies, hotspots, or obstacles with atomic undo commands (`F-DSN-INSPECTOR-004-C-007`).
- [ ] **AC-7 (Extensible Registry & Sibling UI Metadata):** Pluggable `EntityInspectorSectionRegistry` allowing custom/external component registration, with sibling UI metadata descriptors (`DrawingUIMeta`) in `pacdesigner` maintaining 100% decoupling from core engine models (`F-DSN-INSPECTOR-010`).
- [ ] **AC-8 (Scene Entity Creation & Deletion):** Scene tree context menus and toolbar allow adding new drawings with a creation dialog (`ID`, `Type`, `asset`) and deleting drawings via atomic undo (`F-DSN-HIERARCHY-005`).
- [ ] **AC-9 (E2E Automated Verification):** Comprehensive PySide6 E2E test verifying the full workflow (`UC-DSN-003`) following the Page Object facade pattern and Action-State DSL.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Architectural Decisions (Resolved via Grilling Session & SPEC-SESSION-010)
- **AD-1 (Decoupled Sibling UI Metadata):** UI metadata descriptors (`InspectorAttributeType`, sibling metadata classes) live strictly in `src/pacdesigner/inspector/metadata/`, ensuring `pacframework` models remain 100% independent of Qt presentation details.
- **AD-2 (Audio Auditioning Backend):** Audio audition preview in `AudioPreviewDialog` uses PySide6's `QMediaPlayer` and `QAudioOutput`, avoiding window/display loop dependencies of Arcade in test or editor environments.
- **AD-3 (Asset Scope & External Import):** Scoped asset pickers browse strictly within relative project asset paths (`assets/backgrounds/`, `assets/audio/`, `assets/objects/`, `assets/sprites/`). An "Import External Asset..." button allows selecting external files via `QFileDialog` and copying them into the project assets directory before assignment.
- **AD-4 (Unified Drawing Inspector with Focus Anchor):** `DrawingInspector` acts as a composite scroll container hosting collapsible component cards. When receiving item IDs formatted like `<drawing_id>:<component>`, it identifies the target component section, expands it, and calls `scroll_to_section(component_name)` with temporary highlight styling.
- **AD-5 (Drawing Creation Dialog Flow):** Adding a drawing from the scene tree context menu or toolbar opens a modal dialog (`AddDrawingDialog`) requiring: unique `ID`, `Type` selection (`static_img_object` vs `animated_sprite`), and initial asset selection via `ScopedAssetPicker`. It instantiates the drawing model centered in view with default dimensions.
- **AD-6 (Static Drawing Drawbox & Aspect Ratio):** `StaticImageDrawingModel` inspector exposes double spinboxes for drawbox coordinates ($X_1, Y_1, X_2, Y_2$) with an "Aspect Lock" toggle. When locked, changing either width or height dynamically calculates the other dimension using native pixel dimensions obtained via `QImageReader`.
- **AD-7 (Component Persistence Model):** Components on drawings directly mutate the underlying drawing model attributes (`hotspot`, `movement`, `blocks_movement`, `perspective_scaling`). No separate external arrays or schema alterations are required.
- **AD-8 (Atomic Reversible Commands):**
  - `AttachEntityComponentCommand(context, drawing_id, component_type, default_data)`
  - `DetachEntityComponentCommand(context, drawing_id, component_type)`
  - `AddDrawingCommand(context, drawing_model)`
  - `DeleteDrawingCommand(context, drawing_id)`
  - `UpdateEnvironmentPropertyCommand(context, bg_image, fg_image, audio_config)`
  - `UpdatePlayerPropertyCommand(context, start_point, initial_action, perspective_scaling)`
  - `UpdateEntranceCommand(context, entrance_id, entrance_model)` / `DeleteEntranceCommand(context, entrance_id)`

#### 3.2 Pre-Flight Module Size & Decomposition Check (CDE-PYT-018 / CDE-TST-011)
To ensure no file exceeds 400 LOC, inspector sections, pickers, and dialogs are decomposed into focused submodules:

| Planned File Path | Current LOC | Estimated Addition | Action / Strategy |
| :--- | :--- | :--- | :--- |
| `src/pacdesigner/inspector/inspector_panel.py` | 71 | +40 | Route environment, player, entrances, and drawing subnodes |
| `src/pacdesigner/inspector/drawing_inspector.py` | 219 | -120 | Refactor into composite card coordinator using registry |
| `src/pacdesigner/inspector/environment/environment_inspector.py` | NEW | ~120 | Background and foreground image inspector |
| `src/pacdesigner/inspector/environment/audio_inspector.py` | NEW | ~150 | Multi-channel audio inspector with volume sliders |
| `src/pacdesigner/inspector/player/player_inspector.py` | NEW | ~130 | Player start and perspective scaling section |
| `src/pacdesigner/inspector/player/entrances_inspector.py` | NEW | ~140 | Scene entrances table widget and actions |
| `src/pacdesigner/inspector/dialogs/scoped_asset_picker.py` | NEW | ~160 | Scoped visual image asset picker with thumbnails |
| `src/pacdesigner/inspector/dialogs/audio_preview_picker.py` | NEW | ~140 | Scoped audio picker with QMediaPlayer preview |
| `src/pacdesigner/inspector/registry/entity_section_registry.py` | NEW | ~100 | Pluggable component section registry |
| `src/pacdesigner/commands/drawing_commands.py` | 53 | +120 | Add AddDrawingCommand, DeleteDrawingCommand, Attach/DetachComponent |
| `src/pacdesigner/commands/scene_property_commands.py` | NEW | ~160 | Environment, audio, player, and entrances commands |
| `tests/functional/unit/pacdesigner/inspector/dialogs/test_scoped_asset_picker.py` | NEW | ~150 | Unit tests for scoped asset picker and thumbnail caching |
| `tests/functional/unit/pacdesigner/inspector/dialogs/test_audio_preview_picker.py` | NEW | ~140 | Unit tests for audio preview dialog with mock player |
| `tests/functional/unit/pacdesigner/inspector/environment/test_environment_inspector.py` | NEW | ~130 | Unit tests for environment background and foreground |
| `tests/functional/unit/pacdesigner/inspector/environment/test_audio_inspector.py` | NEW | ~150 | Unit tests for audio inspector and channels |
| `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | NEW | ~130 | Unit tests for player start position and scaling |
| `tests/functional/unit/pacdesigner/inspector/player/test_entrances_inspector.py` | NEW | ~140 | Unit tests for entrances table editor |
| `tests/functional/unit/pacdesigner/inspector/registry/test_entity_section_registry.py` | NEW | ~120 | Unit tests for section registry and fallback |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | 134 | +50 | Updated unit tests matching unified card layout |
| `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | NEW | ~160 | Unit tests for environment and player commands |
| `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` | NEW | ~220 | E2E test executing UC-DSN-003 |

#### 3.3 Work Packages (Sequential Execution)
- **WP1: Scoped Asset Pickers & Audio Audition Dialogs**
  - Implement `ThumbnailCache`, `ScopedAssetPickerDialog`, and `AudioPreviewPickerDialog` in `src/pacdesigner/inspector/dialogs/`.
  - Unit tests verifying scoped path containment, thumbnail resolution, and headless mock playback.
  - Verification: Targeted pytest + fast pre-flight check.
- **WP2: Environment & Audio Property Inspectors**
  - Implement `EnvironmentInspector` (background/foreground image paths, dimensions, browse button).
  - Implement `AudioInspector` (music & ambience collapsible cards, volume sliders, loop toggles, fade controls).
  - Add `UpdateEnvironmentPropertyCommand` to `src/pacdesigner/commands/scene_property_commands.py`.
  - Verification: Targeted pytest + fast pre-flight check.
- **WP3: Player & Entrances Property Inspectors**
  - Implement `PlayerInspector` (start point $X, Y$ coordinate spinners, initial action dropdown, perspective scaling).
  - Implement `EntrancesInspector` (table widget showing entrances, coordinates, direction dropdown, add/remove buttons).
  - Add player and entrance commands to `src/pacdesigner/commands/scene_property_commands.py`.
  - Verification: Targeted pytest + fast pre-flight check.
- **WP4: Extensible Section Registry & Unified Composite Drawing Inspector**
  - Implement `EntityInspectorSectionRegistry` and component section protocol in `src/pacdesigner/inspector/registry/`.
  - Decompose `DrawingInspector` into card-based container supporting focus anchors (`scroll_to_section`).
  - Add drawbox numeric controls with auto-aspect calculation for `StaticImageDrawingModel`.
  - Implement dynamic component attachment/detachment actions (`[+ Add Component]`).
  - Add `AddDrawingCommand`, `DeleteDrawingCommand`, `AttachEntityComponentCommand`, `DetachEntityComponentCommand` in `src/pacdesigner/commands/drawing_commands.py`.
  - Verification: Targeted pytest + fast pre-flight check.
- **WP5: Hierarchy Tree Integration & Drawing Creation Dialog**
  - Wire tree selection in `SceneTreeView` / `InspectorPanel` for environment, player, and drawing subnodes.
  - Add tree context menus and toolbar action for "Add Drawing..." dialog and "Delete Drawing".
  - Verification: Targeted pytest + fast pre-flight check.
- **WP6: E2E Automated Verification & Full QA Quality Gate**
  - Implement `tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py` executing `UC-DSN-003` via `DesignerAppDriver`.
  - Run full QA suite: `poetry run python run_qa.py` (>90% coverage, Pyright, Ruff).

---

## II. HOW (Execution & Tracking)

### Architectural Decisions & Structural Changes
1. **Scoped Asset Pickers (ScopedAssetPicker & AudioPreviewPicker)**:
   - Implemented thumbnail cache in src/pacdesigner/inspector/dialogs/thumbnail_cache.py loading pixmaps via QImageReader scaled to 64x64.
   - Built ScopedAssetPicker dialog restricted to subfolders under context.project_root (assets/objects, assets/backgrounds, etc.) with external file import.
   - Built AudioPreviewPicker audition dialog wrapping QMediaPlayer and QAudioOutput with play/stop preview controls.
2. **Environment & Multi-Channel Audio Inspectors**:
   - Implemented EnvironmentInspector supporting background and foreground layers with scoped asset browsing.
   - Implemented AudioInspector managing independent music (BGM) and ambience channels with synchronized volume slider/spinbox and fade-in duration.
   - Added reversible UpdateEnvironmentPropertyCommand under src/pacdesigner/commands/scene_property_commands.py.
3. **Player Spawn & Entrances Table Inspectors**:
   - Implemented PlayerInspector for start point coordinate editing and optional perspective scaling configuration.
   - Implemented EntrancesInspector with QTableWidget to view, add, modify, and delete scene transitions with SetEntranceCommand and RemoveEntranceCommand.
4. **Drawing Component Lifecycle & Decomposed Inspector**:
   - Implemented EntityInspectorSectionRegistry under src/pacdesigner/inspector/registry/.
   - Extracted visual drawbox editing into src/pacdesigner/inspector/drawing_visual_section.py ensuring compliance with the <= 400 LOC limit (CDE-PYT-018).
   - Implemented unified card-based DrawingInspector supporting focus anchors via focus_section and dynamic component attachment/detachment (AttachEntityComponentCommand, DetachEntityComponentCommand).
5. **Tree View Context Menus & Modal Creation**:
   - Created AddDrawingDialog supporting static images, moving images, and animated character sprites.
   - Connected SceneTreeView context menu to add and delete drawings with atomic undo integration.
6. **E2E Automation**:
   - Created tests/functional/e2e/pacdesigner/test_inspector_lifecycle_e2e.py covering all 5 steps of UC-DSN-003 using DesignerAppDriver.step(...).

---

## III. QA (Verification & Quality Gate)

### Automated Test Runs & Pre-Flight Status
- [x] `poetry run python run_qa.py` (Full QA Gate passed cleanly in 128.8s; all 14 stages green)
- **Ruff Format**: PASSED (clean formatting across framework and demo game).
- **Ruff Lint**: PASSED (all rule sets clean, 0 warnings/errors).
- **Pyright Type Check**: PASSED (0 errors, 0 warnings in standard mode).
- **Pytest Functional Tests**: PASSED (all unit and canvas suites passing).
- **Pytest E2E Tests**: PASSED (test_inspector_lifecycle_e2e.py passing with step announcements).
- **Pytest Compliance Suite**: PASSED (100% compliant with all architectural rules, including keyword-only calls, module sizing, and backwards-compatibility shim checks).
- **Full QA Gate (run_qa.py)**: PASSED cleanly in 128.8s. All checks passed.

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 12 user turns / 740 agent steps
- **Phases (Tools & Turns):** Prep: 120 tools (6 user turns) | Impl: 585 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 13 calls (before first code edit) | Prep Orient: 120 calls
- **Total Tool Invocations:** 705
- **Top Tools:** `run_command`: 332 (47.1%), `edit_file`: 117 (16.6%), `manage_task`: 113 (16.0%), `read_file`: 65 (9.2%), `write_file`: 44 (6.2%)
- **Code Churn:** +3265 / -1180 lines (Net: +2085, Total: 4445 across 43 files)
- **Read-to-Write Ratio:** 0.70 | **AST-to-View Ratio:** 1.91 | **Targeted Inspection Ratio:** 1.91

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md`
  - `drawing_inspector.py` (7 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/drawing_inspector.py`
  - `scene_tree_view.py` (5 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/hierarchy/scene_tree_view.py`
  - `DSN-INSPECTOR.md` (4 views): `c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-INSPECTOR.md`
  - `TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md` (4 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/planned/TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md`
  - `audio_inspector.py` (4 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/inspector/environment/audio_inspector.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Frequent file inspection (9x on 'TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (7x on 'drawing_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (5x on 'scene_tree_view.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'DSN-INSPECTOR.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'TASK-225-scene-designer-property-inspectors-asset-pickers-and-drawing-component-lifecycle.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (4x on 'audio_inspector.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (13 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 High orientation overhead without index consultation. Consult 'code_index.json', 'test_index.json', or MCP tools to map symbols and tests rapidly.
- 💡 Multiple failed commands detected (25 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (26 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.
- 💡 Extensive file inspections (65 file read calls) without consulting architectural indexes. Consult 'code_index.json', 'test_index.json', or MCP tools first to map symbols and tests efficiently.

### 4. Actionable Lessons Learned for Repository
- **LL-IMP-003: Headless Modals and Native Dialogs in PySide6 Tests**: Incremented in `docs/engineering/lessons_learned.md`. When testing modal dialogs (`AddDrawingDialog`, `ScopedAssetPicker`) in headless environments, ensure synthetic events or direct accept/reject invocations bypass native blocking event loops.
- **Decomposed Inspector Modules (CDE-PYT-018)**: When constructing complex composite inspectors (like `DrawingInspector`), proactively decouple visual coordinate boxes (`DrawingVisualSection`) and dynamic component sections into discrete sub-widgets to comfortably remain under the 400 LOC limit.
- **Bi-Directional Test Mirroring (CDE-TST-001)**: Unit tests must strictly mirror production module paths under `src/pacdesigner/` rather than bundling tests into cross-cutting test files.


## V. Post-Implementation & Archiving
<!-- To be executed during finalize-task -->
