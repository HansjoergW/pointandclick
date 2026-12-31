---
id: TASK-335
title: Add Per-Scene Player Drop Shadow Configuration and Default False Semantics
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-335: Add Per-Scene Player Drop Shadow Configuration and Default False Semantics."
tags: [task, feature_implementation]
---

# TASK-335: Add Per-Scene Player Drop Shadow Configuration and Default False Semantics

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [GAME-WORLD-SHOWCASE.md](../../../product/specs/game/GAME-WORLD-SHOWCASE.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-TST-001`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `21cffb51-b947-47ab-bdaf-c31e9630679d`
  - **Implementation Conversation ID:** `a7798f33-7770-4534-98c3-0cfdb95cfbaf`
  - **Retrospective Conversation ID:** `None`
  - **Design & Thought Log:** [TASK-335-thoughts.md](../../../scratch/TASK-335-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-335-preparation-logs.zip](./TASK-335-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-335-logs.zip](./TASK-335-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-335-retro-logs.zip](./TASK-335-retro-logs.zip) (Optional)

## Mandatory Task Guardrails (Non-Negotiable)
- 🚫 **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- 🚫 **No Backwards Compatibility / Legacy Shims:** Cleanly replace or delete old structures; do not keep deprecated shims or unused fallback code.
- 🛠️ **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- 🛠️ **Semantic Symbol Refactoring:** Always use the AST Refactoring Tool (`refactor-symbol` / `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`) for renaming classes, methods, or modules. Never use manual text-search-and-replace.
- 🔒 **Zero Positional Arguments Policy:** Public methods and dataclasses/constructors must enforce keyword-only arguments (`*`).
- 🔍 **Strict 3-Stage Orientation Funnel (Module-Map -> AST MCP -> Targeted View):**
  1. **Bird's Eye:** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={})` to identify subsystem responsibilities and package entrypoints before touching unfamiliar modules.
  2. **AST Navigation (MCP Primary):** Explore package inventories, symbol signatures, methods, docstrings, dependencies, refactoring impact, class hierarchies, and test suites directly via `call_mcp_tool(ServerName="ast-inspector", ...)` (`ast_get_map`, `ast_get_modules`, `ast_find_symbol`, `ast_get_outline`, `ast_get_imports`, `ast_get_signature`, `ast_get_body`, `ast_get_callers`, `ast_get_subclasses`, `ast_get_impact`, `ast_find_tests`, `ast_get_test_func`). Fall back to `inspect_ast.py` CLI only if the MCP server is unavailable.
  3. **Targeted View Only:** Exploratory full-file reads (`view_file`) on Python source files (>200 lines) and raw index files are strictly prohibited. `view_file` is reserved exclusively for pinpointing exact line ranges immediately before applying edits with `replace_file_content`.
- 🧭 **Strict Ubiquitous Language:** Adhere 100% to terms in `docs/domain/glossary.md` (no "Screen", "Click Zone", etc.).
- 🧪 **Test-First & QA Gate:** All changes must maintain >90% test coverage and pass `poetry run python run_qa.py` (Ruff, Pyright, Pytest).

---

## I. WHAT (Definition & Scope)
<!--
To be filled out during the task planning phase and frozen after review. 
No modifications allowed during implementation without moving the task back to UNDER_REVIEW.
-->

### 1. Goal
Enable per-scene declarative `draw_shadow` configuration for the `Player` (`PlayerSceneModel` in `scene.yaml`, runtime `PlayerCharacterEntity` / `SceneManager` wiring, and `pacdesigner` `PlayerInspector`), unify the default value of `draw_shadow` to `False` across both drawables (`AnimatedSpriteDrawingModel`, `MovingImageDrawingModel`, `MovingEntity`) and `Player`, formalize the corresponding constraints in `FW-SCENE-RENDERING` / `DSN-INSPECTOR` (and align `GAME-WORLD-SHOWCASE` / `demo_game` scenes), and document `draw_shadow` in the user documentation under `docs/user/`.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Per-Scene Player Shadow Config):** `PlayerSceneModel` declares `draw_shadow: bool = False`, serialized/deserialized cleanly in `scene.yaml` / `scene.json`.
- [x] **AC-2 (Unified Default `False`):** `AnimatedSpriteDrawingModel.draw_shadow`, `MovingImageDrawingModel.draw_shadow`, `PlayerSceneModel.draw_shadow`, `MovingEntity.draw_shadow`, and `PlayerCharacterEntity.draw_shadow` all default to `False`.
- [x] **AC-3 (Runtime Scene Transition Wiring):** `SceneTransitionCoordinator` applies `scene_model.player.draw_shadow` to `player.draw_shadow` on every scene load/transition so `EntitySpriteRenderer` renders or suppresses the player's ground drop shadow per scene.
- [x] **AC-4 (Scene Designer Inspector & Undo):** `PlayerInspector` exposes a `Render drop shadow` checkbox bound to `player.draw_shadow` (default `False`) backed by `UpdatePlayerPropertyCommand` (atomic redo/undo + in-place refresh); `DrawingVisualSection` defaults unchecked (`False`) when unset; `create_player_element` passes `player_config.draw_shadow` rather than hardcoded `True`.
- [x] **AC-5 (Spec & Demo Alignment):** New constraints `F-FW-SCENE-RENDERING-004-C-006`, `F-DSN-INSPECTOR-004-C-011`, and `F-DSN-INSPECTOR-009-C-005` are defined, hash-synced, and covered by unit + E2E tests (`e2e_coverage.yaml`); `GAME-WORLD-SHOWCASE` (`F-GAME-WORLD-SHOWCASE-005-C-003`) and `demo_game/assets/scenes/noir/room_street/scene.yaml` explicitly opt into `draw_shadow: true` for `player` and `old_man`.
- [x] **AC-6 (User Documentation & `scene.yaml` Reference Table):** `docs/user/framework/content-author/scene-schema-reference.md` provides a consolidated reference table of all `scene.yaml` configuration options (fields, types, defaults, descriptions), linked from `docs/user/framework/README.md` and `scenes-and-rendering.md`; `draw_shadow` (default `false`) is documented for both drawables and `player` in `scenes-and-rendering.md` and `docs/user/designer/property-inspectors.md`.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-004-C-006` | Constraint | `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` default `draw_shadow: bool = False`; `SceneTransitionCoordinator` applies `scene_model.player.draw_shadow` per scene. | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-011` | Constraint | `DrawingInspector` (`DrawingVisualSection`) exposes `Render drop shadow` checkbox defaulting to `False` with atomic `QUndoCommand`. | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-009-C-005` | Constraint | `PlayerInspector` exposes `Render drop shadow` checkbox bound to `player.draw_shadow` (default `False`) via `UpdatePlayerPropertyCommand`. | [x] | [x] | [x] |
| `F-GAME-WORLD-SHOWCASE-005-C-003` | Constraint | Updated wording: `room_street` showcases opt-in `draw_shadow: true` on grounded actors (`player`, `old_man`) vs default shadow-free aerial/ambient drawables. | [x] | [x] | [x] |

- **Data Model Changes:**
  - `PlayerSceneModel` (`src/pacframework/core/scene/models.py`): add `draw_shadow: bool = Field(default=False, description="Whether to render a ground drop shadow for the player in this scene.")`.
  - `AnimatedSpriteDrawingModel` (`src/pacframework/rendering/drawables/animated_sprite.py`): change `draw_shadow` default from `True` to `False`.
  - `MovingImageDrawingModel` (`src/pacframework/rendering/drawables/moving_image.py`): already `default=False` (verified).
  - `MovingEntity.__init__` and `PlayerCharacterEntity.__init__` (`src/pacframework/core/scene/entities.py`): default `draw_shadow: bool = False` (keyword-only).
- **Interface & API Changes:**
  - `UpdatePlayerPropertyCommand.__init__` (`src/pacdesigner/commands/scene_property_commands.py`): add keyword-only parameter `draw_shadow: bool | None = None` with full undo/redo snapshot restoration.
  - `SceneTransitionCoordinator` (`src/pacframework/presentation/coordinators/scene_coordinator.py`): set `self.player.draw_shadow = scene_model.player.draw_shadow` during scene transition alongside `perspective_scaling`.
- **Design Decisions & Patterns:**
  - Opt-in drop shadows (`default=False`) prevent unexpected ground ovals under aerial/ambient/stylized sprites and keep `player` and `drawings` consistent.
  - `PlayerInspector` follows `P-CDE-QT6-001` / `CDE-QT6-008` (signal blocking in `refresh()`, keyword-only slot `_on_draw_shadow_toggled(*, checked: bool)` connected via explicit lambda adapter).
  - Consolidated `scene.yaml` reference table lives in a dedicated `docs/user/framework/content-author/scene-schema-reference.md` guide (valid YAML frontmatter per `DOC-GEN-002` / `LL-IMP-023`) linked from `docs/user/framework/README.md` and `scenes-and-rendering.md` to keep `scenes-and-rendering.md` concise and navigable.
- **Declarative Overrides & Behavior Suppression:**
  - Drop shadow rendering is controlled strictly via declarative `draw_shadow: bool` fields on `PlayerSceneModel`, `AnimatedSpriteDrawingModel`, and `MovingImageDrawingModel` (no runtime monkey-patching).
- **Target Files & Work Packages:**
  - [x] **WP1: Specification Updates (Spec-First)**
    - Specs: `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/specs/game/GAME-WORLD-SHOWCASE.md`
    - Gate: `poetry run python -m tools.ase_compliance sync-spec-hashes` -> `git commit`
  - [x] **WP2: Framework Core Models, Entity Defaults & Scene Transition Wiring**
    - Source:
      - `src/pacframework/core/scene/models.py`
      - `src/pacframework/core/scene/entities.py`
      - `src/pacframework/rendering/drawables/animated_sprite.py`
      - `src/pacframework/presentation/coordinators/scene_coordinator.py`
    - Tests:
      - `tests/functional/unit/pacframework/core/scene/test_models.py`
      - `tests/functional/unit/pacframework/core/scene/test_entities.py`
      - `tests/functional/unit/pacframework/core/scene/test_entities_perspective_scaling.py`
      - `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`
      - `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
      - `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`
      - `tests/functional/unit/pacframework/core/navigation/controllers/test_patrol.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP3: Scene Designer (`pacdesigner`) Player & Drawing Shadow Controls + Projection Alignment**
    - Source:
      - `src/pacdesigner/commands/scene_property_commands.py`
      - `src/pacdesigner/inspector/player/player_inspector.py`
      - `src/pacdesigner/inspector/drawing_visual_section.py`
      - `src/pacdesigner/canvaspane/projection/drawable_projection.py`
    - Tests:
      - `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`
      - `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`
      - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
      - `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
    - Gate: Targeted pytest + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP4: Demo Game Alignment, E2E Tests, Use Cases & `e2e_coverage.yaml`**
    - Source / Content:
      - `demo_game/assets/scenes/noir/room_street/scene.yaml`
      - `demo_game/tests/compliance/test_world_showcase_specs.py`
    - E2E Tests & Use Cases:
      - `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py`
      - `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py`
      - `docs/product/usecases/fw/e2e_coverage.yaml` & `docs/product/usecases/dsn/e2e_coverage.yaml` (plus corresponding `UC-*.md` scenario updates)
    - Gate: Targeted E2E pytest + `e2e-coverage` check (`fw` & `dsn`) + `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP5: User Documentation & Consolidated `scene.yaml` Reference Table**
    - Docs:
      - `docs/user/framework/content-author/scene-schema-reference.md` (new consolidated `scene.yaml` reference table)
      - `docs/user/framework/README.md`
      - `docs/user/framework/content-author/scenes-and-rendering.md`
      - `docs/user/designer/property-inspectors.md`
    - Gate: `poetry run python run_qa.py --preflight` -> `git commit`
  - [x] **WP6: Compliance, Independent Audit & Full Quality Gate**
    - Verification: `poetry run python run_qa.py` (Full monolithic QA gate) + Independent read-only subagent audit -> final atomic commit

- **Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011):**
  | Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
  | :--- | :--- | :---: | :---: | :--- |
  | `src/pacframework/core/scene/models.py` | Source | 152 | +5 | Keep (green zone) |
  | `src/pacframework/core/scene/entities.py` | Source | 390 | +4 | Keep (green zone) |
  | `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 180 | +0 | Keep (green zone) |
  | `src/pacframework/presentation/coordinators/scene_coordinator.py` | Source | 146 | +2 | Keep (green zone) |
  | `src/pacdesigner/commands/scene_property_commands.py` | Source | 296 | +20 | Keep (green zone) |
  | `src/pacdesigner/inspector/player/player_inspector.py` | Source | 297 | +30 | Keep (green zone) |
  | `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 382 | +1 | Keep (green zone) |
  | `src/pacdesigner/canvaspane/projection/drawable_projection.py` | Source | 77 | +1 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/scene/test_models.py` | Test | 111 | +25 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/scene/test_entities.py` | Test | 116 | +20 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/scene/test_entities_perspective_scaling.py` | Test | 79 | +2 | Keep (green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py` | Test | 35 | +15 | Keep (green zone) |
  | `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py` | Test | 167 | +10 | Keep (green zone) |
  | `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py` | Test | 187 | +25 | Keep (green zone) |
  | `tests/functional/unit/pacframework/core/navigation/controllers/test_patrol.py` | Test | 68 | +2 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py` | Test | 143 | +25 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py` | Test | 87 | +35 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 110 | +20 | Keep (green zone) |
  | `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py` | Test | 287 | +15 | Keep (green zone) |
  | `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 301 | +35 | Keep (green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 164 | +25 | Keep (green zone) |
  | `tests/functional/e2e/pacdesigner/test_e2e_inspector_geometry_and_scene.py` | E2E Test | 177 | +25 | Keep (green zone) |
  | `demo_game/tests/compliance/test_world_showcase_specs.py` | Demo Compliance Test | 88 | +5 | Keep (green zone) |
- **ADR Reference:** None required (extends existing declarative scene & inspector patterns).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).
*(Minor addition within WP3 design: added `UpdateDrawingShadowCommand` in `src/pacdesigner/commands/drawing_commands.py` so `DrawingVisualSection._on_draw_shadow_toggled` dispatches an atomic `QUndoCommand` per `F-DSN-INSPECTOR-004-C-011` instead of mutating directly via `update_drawing_properties`.)*

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: Framework Scene Models, Entities & Coordinator (WP2)**
  - [MODIFY] `src/pacframework/core/scene/models.py` (`PlayerSceneModel.draw_shadow: bool = False`)
  - [MODIFY] `src/pacframework/core/scene/entities.py` (`MovingEntity.__init__` & `PlayerCharacterEntity.__init__` default `draw_shadow: bool = False`)
  - [MODIFY] `src/pacframework/rendering/drawables/animated_sprite.py` (`AnimatedSpriteDrawingModel.draw_shadow: bool = False`)
  - [MODIFY] `src/pacframework/presentation/coordinators/scene_coordinator.py` (`SceneTransitionCoordinator.change_scene` applies `scene.player.draw_shadow`)
- [x] **Component: Scene Designer Commands, Inspectors & Projection (WP3)**
  - [MODIFY] `src/pacdesigner/commands/scene_property_commands.py` (`UpdatePlayerPropertyCommand` `draw_shadow` support)
  - [MODIFY] `src/pacdesigner/commands/drawing_commands.py` (`UpdateDrawingShadowCommand`)
  - [MODIFY] `src/pacdesigner/inspector/player/player_inspector.py` (`Render drop shadow` checkbox + `_on_draw_shadow_toggled`)
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py` (default `False` on `draw_shadow=None`, atomic `UpdateDrawingShadowCommand`)
  - [MODIFY] `src/pacdesigner/canvaspane/projection/drawable_projection.py` (`create_player_element` uses `player_config.draw_shadow`)
- [x] **Component: Specs, Demo Game & User Documentation (WP1, WP4, WP5)**
  - [MODIFY] `docs/product/specs/fw/FW-SCENE-RENDERING.md`, `docs/product/specs/dsn/DSN-INSPECTOR.md`, `docs/product/specs/game/GAME-WORLD-SHOWCASE.md`
  - [MODIFY] `demo_game/assets/scenes/noir/room_street/scene.yaml`
  - [NEW] `docs/user/framework/content-author/scene-schema-reference.md`
  - [MODIFY] `docs/user/framework/README.md`, `docs/user/framework/content-author/scenes-and-rendering.md`, `docs/user/designer/property-inspectors.md`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [MODIFY] `tests/functional/unit/pacframework/core/scene/test_models.py`, `test_entities.py`, `test_entities_perspective_scaling.py`
  - [MODIFY] `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/coordinators/test_scene_coordinator.py`
  - [MODIFY] `tests/functional/unit/pacframework/core/navigation/controllers/test_patrol.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/commands/test_scene_property_commands.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/player/test_player_inspector.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
  - [MODIFY] `tests/functional/unit/pacdesigner/canvaspane/projection/test_drawable_projection.py`
- [x] **E2E & Demo Compliance Tests**
  - [MODIFY] `demo_game/tests/compliance/test_world_showcase_specs.py`
  - [MODIFY] `tests/functional/e2e/pacframework/support/gameplay_driver.py`, `test_e2e_fw_scene_rendering.py`
  - [MODIFY] `tests/functional/e2e/pacdesigner/support/inspector_driver.py`, `test_e2e_inspector_drawables_and_components.py`, `test_e2e_inspector_geometry_and_scene.py`
  - [MODIFY] `docs/product/usecases/fw/e2e_coverage.yaml`, `UC-FW-004-scene-rendering-parallax-and-sprites.md`
  - [MODIFY] `docs/product/usecases/dsn/e2e_coverage.yaml`, `UC-DSN-003-property-inspector-editing-and-component-lifecycle.md`, `UC-DSN-012-inspector-geometry-environment-player-and-parallax.md`

### 3. Execution Log / Notes
- **WP1:** Verified `F-FW-SCENE-RENDERING-004-C-006`, `F-DSN-INSPECTOR-004-C-011`, and `F-DSN-INSPECTOR-009-C-005` in `DEFINED` state; updated `F-GAME-WORLD-SHOWCASE-005-C-003` wording to reflect opt-in `draw_shadow: true` semantics and synchronized spec hashes.
- **WP2:** Added `PlayerSceneModel.draw_shadow: bool = False`, unified `draw_shadow: bool = False` defaults across `AnimatedSpriteDrawingModel`, `MovingEntity`, and `PlayerCharacterEntity`, wired `self.player.draw_shadow = scene.player.draw_shadow` in `SceneTransitionCoordinator.change_scene`, and added/updated unit tests (39/39 passed; preflight clean except expected WP4 `F-GAME-WORLD-SHOWCASE-005-C-003` hash drift).
- **WP3:** Added `draw_shadow` support to `UpdatePlayerPropertyCommand`, added `Render drop shadow` checkbox to `PlayerInspector`, updated `DrawingVisualSection.refresh` default to `False`, and wired `create_player_element` to `player_config.draw_shadow` with mirrored unit tests (20/20 passed).
- **WP4:** Opted `player` and `old_man` into `draw_shadow: true` in `demo_game/assets/scenes/noir/room_street/scene.yaml`, updated `test_world_showcase_specs.py` (hash `cf597`), added E2E tests for `F-FW-SCENE-RENDERING-004-C-006`, `F-DSN-INSPECTOR-004-C-011`, and `F-DSN-INSPECTOR-009-C-005` (16/16 passed), and updated `e2e_coverage.yaml` and `UC-*.md` (`fw` and `DSN-INSPECTOR` 0 uncovered).
- **WP5:** Created `docs/user/framework/content-author/scene-schema-reference.md`, linked it from `docs/user/framework/README.md` and `scenes-and-rendering.md`, and documented opt-in `draw_shadow` (default `false`) in `scenes-and-rendering.md` and `docs/user/designer/property-inspectors.md`.
- **WP6 (Independent Subagent Audit):** Read-only `research` subagent (`688ef5b5-ef29-4fef-90c1-9a4658a3691c`) verified AC-1..AC-5 and guardrails (`PASS`), and flagged 5 Pydantic field/default accuracy discrepancies in `scene-schema-reference.md` (`z_index` default `-10`, `MovingImageDrawingModel.width/height` default `32`, `SceneModel.hotspots` required, `HotspotModel` fields/defaults, `SceneAudioTrackModel` naming, `StaticImageDrawingModel.drawbox` optional). All 5 items were corrected immediately before running the full QA gate.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** Targeted WP2/WP3/WP4 suites + full `Pytest Functional` / `Pytest E2E` / `Pytest Compliance` -> `poetry run python run_qa.py` (all 15 checks passed)
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format/Lint, Pyright Framework + Demo Game, ASE Static Compliance Check, Docstring Audit Cache Check all PASS)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (97.13s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.32s)
  [PASS]  Pyright Type Check (Framework) (43.86s)
  [PASS]  ASE Static Compliance Check (47.19s)
  [PASS]  Pytest Functional (Framework) (61.18s)
  [PASS]  Pytest E2E (Scene Designer) (19.91s)
  [PASS]  Pytest E2E (Framework) (13.37s)
  [PASS]  Pytest Tools (56.21s)
  [PASS]  Pytest Repository Scripts (14.47s)
  [PASS]  Pytest Agent Skills (48.26s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.23s)
  [PASS]  Pyright Type Check (Demo Game) (6.66s)
  [PASS]  Pytest Functional (Demo Game) (16.53s)
  [PASS]  Pytest Compliance (Demo Game) (13.46s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 71 agent steps
- **Phases (Tools & Turns):** Prep: 9 tools (2 user turns) | Impl: 153 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 20 calls (before first code edit) | Prep Orient: 9 calls
- **Total Tool Invocations:** 162
- **Top Tools:** `edit_file`: 50 (30.9%), `read_file`: 36 (22.2%), `run_command`: 28 (17.3%), `call_mcp_tool`: 22 (13.6%), `update_focus`: 16 (9.9%)
- **Code Churn:** +1040 / -372 lines (Net: +668, Total: 1412 across 39 files)
- **Read-to-Write Ratio:** 1.20 | **AST-to-View Ratio:** 0.61 | **Targeted Inspection Ratio:** 0.64

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (20 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (4 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (4 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- Audited `docs/engineering/lessons_learned.md` for `TASK-335` (no recurring pitfalls triggered; zero failed edits, first-pass full QA).
- Verify inspector checkbox handlers against `QUndoStack` count in unit tests: `DrawingVisualSection._on_draw_shadow_toggled` previously bypassed the undo stack via `update_drawing_properties`, which was caught immediately by the new unit test and resolved with `UpdateDrawingShadowCommand`.
- Cross-check newly authored YAML schema reference tables field-by-field against Pydantic v2 models before finalizing (caught and fixed 5 default/type mismatches during the independent read-only audit).


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-335-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

