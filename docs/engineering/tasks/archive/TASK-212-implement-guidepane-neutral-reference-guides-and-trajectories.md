---
id: TASK-212
title: "implement-guidepane-neutral-reference-guides-and-trajectories"
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Implement Phase 3 GuidePane (Z=2) in Canvas 3-Pane Architecture: non-interactive walkbox/exit/hotspot polygons, obstacle footprints, anchor points, animation bounding frames, and movement trajectories."
tags: [task, feature_implementation, designer, canvaspane, guide_pane, walkbox, hotspot, gizmos, trajectories]
---

# TASK-212: Implement GuidePane Neutral Reference Guides and Trajectories

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Specification: [docs/product/specs/dsn/DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-009`)
  - SpecSession: [docs/engineering/specs/archive/SPEC-SESSION-007-designer-canvas-guidepane-refinement.md](../../specs/archive/SPEC-SESSION-007-designer-canvas-guidepane-refinement.md)
  - ADR Reference: [ADR-012: Scene Designer Canvas 3-Pane Architecture](../../../product/architecture/adr/ADR-012-scene-designer-canvas-3-pane-architecture.md)
  - Subsystem Reference: [Scene Designer Canvas Subsystem](../../../product/architecture/subsystems/scene_designer_canvas.md)
  - Migration Backlog: [Phase 3: GuidePane — Neutral Reference Wireframes & Trajectories](../../backlogs/canvas_3_pane_migration_backlog.md#phase-3-guidepane--neutral-reference-wireframes--trajectories)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `63cec6f2-dc78-43f2-a9df-16b4aeb7dd3a`
  - **Implementation Conversation ID:** `63cec6f2-dc78-43f2-a9df-16b4aeb7dd3a`
  - **Retrospective Conversation ID:** `63cec6f2-dc78-43f2-a9df-16b4aeb7dd3a`
  - **Design & Thought Log:** [TASK-212-thoughts.md](../../../scratch/TASK-212-thoughts.md)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-212-preparation-logs.zip](./TASK-212-preparation-logs.zip)
    - Implementation Logs: [TASK-212-logs.zip](./TASK-212-logs.zip)
    - Retrospective Logs: [TASK-212-retro-logs.zip](./TASK-212-retro-logs.zip)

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
Implement Phase 3 of the Scene Designer Canvas 3-Pane Architecture: the neutral reference guides plane (`GuidePane`, Z=2). GuidePane provides a 100% passive, non-interactive visual overlay displaying walkbox polygons, distinct exit/hotspot boundaries, target walk-to pins, ground anchor points, animation bounding frames, hatched obstacle footprints, and non-interactive movement trajectories (patrol paths with circular ghost markers and ellipse orbital rings), strictly without text labels and controlled via the global "Show Guide Lines" toolbar toggle.

### 2. Functional & Technical Acceptance Criteria
- [ ] **AC1 (Global Toggle & Default):** `GuidePane` is active by default on scene loading and toggles on/off synchronously via `GuidePane.set_active()` when the global toolbar "Show Guide Lines" action triggers (`F-DSN-CANVAS-009-C-001`).
- [ ] **AC2 (0% Interactivity Guarantee):** All mouse event dispatch methods (`on_mouse_press`, `on_mouse_move`, `on_mouse_release`) on `GuidePane` unconditionally return `False` with zero click interception (`F-DSN-CANVAS-009-C-002`).
- [ ] **AC3 (No Text Labels):** Zero text labels or ID strings are drawn on `GuidePane` (`F-DSN-CANVAS-009-C-003`).
- [ ] **AC4 (Background & Foreground):** `BackgroundElement` and `ForegroundElement` draw nothing in `draw_guide_pane()` (`F-DSN-CANVAS-009-C-004`).
- [ ] **AC5 (Walkbox & Hotspot Color Polygons):** `WalkboxElement` and `HotspotElement` render dashed polygon wireframes with distinct color-coding for walkboxes (cyan/green with translucent fill), exit transitions (purple/magenta), and regular hotspots (amber/orange) (`F-DSN-CANVAS-009-C-005`).
- [ ] **AC6 (Ground Anchor Points):** `PlayerCharacterElement` and static stationary `DrawableElement` render subtle ground anchor point crosshairs at $(x, \text{ground\_y})$ (`F-DSN-CANVAS-009-C-006`).
- [ ] **AC7 (Animated Bounding Frame):** Stationary animated drawings render a neutral bounding frame rectangle matching their scaled idle frame footprint with its baseline aligned to `ground_y` (`F-DSN-CANVAS-009-C-007`).
- [ ] **AC8 (Movement Trajectories):** Moving drawings render non-interactive dashed trajectories with circular ghost markers for patrol waypoints (no numbers) and orbital rings for ellipse movement (`F-DSN-CANVAS-009-C-008`, `F-DSN-CANVAS-009-C-009`).
- [ ] **AC9 (Obstacle Footprints):** Drawings with `blocks_movement = True` render a hatched collision obstacle footprint on `GuidePane` (`F-DSN-CANVAS-009-C-010`).
- [ ] **AC10 (Entrance & Spawn Pins):** `NavigationPointElement` renders entrance direction pins and player spawn crosshairs (`F-DSN-CANVAS-009-C-011`).
- [ ] **AC11 (Walk-To Target Pins):** Hotspots with a defined `walk_to` coordinate render a target pin connected by a thin dashed line to the hotspot polygon (`F-DSN-CANVAS-009-C-012`).
- [ ] **AC12 (ProjectionBuilder Encapsulation):** `SceneProjectionBuilder` decomposes geometry projection into dedicated helper methods and populates `CanvasSceneModel` with `WalkboxElement`, `HotspotElement`, and `NavigationPointElement` instances (`F-DSN-CANVAS-009-C-013`).
- [ ] **AC13 (EditorPane Independence):** Disabling `GuidePane` does not affect or hide the interactive edit handles of the currently selected entity on `EditorPane` (`F-DSN-CANVAS-009-C-014`).

### 3. Architecture & Design Specification (The "Design-Freeze")

#### 3.1 Component Architecture & Layering
```
CanvasPaneManager
    │
    ├── GamePane (Z=1, Background + Drawables + Foreground, Passive)
    ├── GuidePane (Z=2, Neutral Reference Guides & Trajectories, Passive)
    └── EditorPane (Z=3, Selection-Exclusive Handles, Interactive)
```

#### 3.2 Elements to Implement in `src/pacdesigner/canvaspane/elements/`
1. **`walkbox_element.py` (`WalkboxElement`):**
   - Implements `CanvasElement`.
   - `draw_game_pane()`: No-op.
   - `draw_guide_pane()`: Renders dashed polygon boundary with translucent interior.
   - `draw_edit_pane()` / `on_edit_...`: Stubs returning `False` (interactive handles belong to Phase 4 / `EditorPane`).
2. **`hotspot_element.py` (`HotspotElement`):**
   - Implements `CanvasElement`.
   - Checks if hotspot is an exit vs regular interaction to determine stroke color.
   - `draw_guide_pane()`: Renders dashed polygon boundary. If `walk_to` point exists, renders target pin + connecting dashed line.
3. **`navigation_element.py` (`NavigationPointElement`):**
   - Implements `CanvasElement` for scene entrances and player start point.
   - `draw_guide_pane()`: Renders entrance directional arrow pin or spawn crosshair.
4. **Enhancements to `DrawableElement` & `PlayerCharacterElement`:**
   - `DrawableElement.draw_guide_pane()`: Renders ground anchor crosshair, obstacle footprint (if `blocks_movement = True`), animated bounding frame (if animated), and delegates trajectory rendering to `movement.draw_guide()`.
   - `PlayerCharacterElement.draw_guide_pane()`: Renders ground anchor crosshair.

#### 3.3 ProjectionBuilder Proactive Decomposition (`CDE-PYT-018`)
- Current `SceneProjectionBuilder` is at 266 LOC. Adding walkboxes, hotspots, and navigation directly would push it over the 400 LOC ceiling.
- We decompose projection building into dedicated private helpers or a sub-builder (`_create_geometry_elements()`, `_create_walkbox_element()`, `_create_hotspot_element()`, `_create_navigation_elements()`).

#### 3.4 Target Files & Work Packages

- **WP1: Geometry Elements Implementation (`WalkboxElement`, `HotspotElement`, `NavigationPointElement`)**
  - Source:
    - `src/pacdesigner/canvaspane/elements/walkbox_element.py` (NEW)
    - `src/pacdesigner/canvaspane/elements/hotspot_element.py` (NEW)
    - `src/pacdesigner/canvaspane/elements/navigation_element.py` (NEW)
    - `src/pacdesigner/canvaspane/elements/__init__.py` (MODIFY)
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` (NEW)
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py` (NEW)
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_navigation_element.py` (NEW)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP2: Guide Visuals on Existing Elements & MainWindow Wiring (`DrawableElement`, `PlayerCharacterElement`, `GuidePane`, `MainWindow`)**
  - Source:
    - `src/pacdesigner/canvaspane/elements/drawable_element.py` (MODIFY)
    - `src/pacdesigner/canvaspane/elements/player_element.py` (MODIFY)
    - `src/pacdesigner/canvaspane/panes/guide_pane.py` (MODIFY)
    - `src/pacdesigner/app/main_window.py` (MODIFY)
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` (MODIFY)
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py` (MODIFY)
    - `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` (NEW)
    - `tests/functional/unit/pacdesigner/app/test_main_window_panes.py` (NEW or update existing)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP3: SceneProjectionBuilder Integration & Decomposed Geometry Loading**
  - Source:
    - `src/pacdesigner/canvaspane/projection_builder.py` (MODIFY)
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` (MODIFY)
  - Gate: Targeted pytest + `poetry run python run_qa.py --preflight`

- **WP4: Full Quality Gate & Spec Drift Verification**
  - Verification: `poetry run pytest -m spec_compliance` + `poetry run python run_qa.py` (Full monolithic QA gate)

#### 3.5 Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)

| Target File | Type | Current LOC | Est. Additions | Action Required (>200 LOC: Decompose upfront) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacdesigner/canvaspane/elements/walkbox_element.py` | Source | 0 (New) | ~80 | Keep (well below 400 LOC) |
| `src/pacdesigner/canvaspane/elements/hotspot_element.py` | Source | 0 (New) | ~110 | Keep (well below 400 LOC) |
| `src/pacdesigner/canvaspane/elements/navigation_element.py` | Source | 0 (New) | ~85 | Keep (well below 400 LOC) |
| `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 235 | +30 | Keep (target ~265 LOC, below 400) |
| `src/pacdesigner/canvaspane/elements/player_element.py` | Source | 168 | +15 | Keep (target ~183 LOC, below 400) |
| `src/pacdesigner/canvaspane/panes/guide_pane.py` | Source | 53 | +25 | Keep (target ~78 LOC, below 400) |
| `src/pacdesigner/app/main_window.py` | Source | 314 | +10 | Keep (target ~324 LOC, below 400 ceiling) |
| `src/pacdesigner/canvaspane/projection_builder.py` | Source | 266 | +50 | Refactor / Extract helper subroutines to keep <= 320 LOC |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py` | Test | 0 (New) | ~90 | Keep |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py` | Test | 0 (New) | ~110 | Keep |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_navigation_element.py` | Test | 0 (New) | ~85 | Keep |
| `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py` | Test | 0 (New) | ~100 | Keep |
| `tests/functional/unit/pacdesigner/app/test_main_window_panes.py` | Test | 0 (New) | ~75 | Keep |
| `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py` | Test | 265 | +40 | Add dedicated geometry test cases; decompose into `test_projection_builder_geometry.py` if reaching >300 LOC |

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] `src/pacdesigner/canvaspane/elements/walkbox_element.py`
- [x] `src/pacdesigner/canvaspane/elements/hotspot_element.py`
- [x] `src/pacdesigner/canvaspane/elements/navigation_element.py`
- [x] `src/pacdesigner/canvaspane/elements/drawable_element.py`
- [x] `src/pacdesigner/canvaspane/elements/player_element.py`
- [x] `src/pacdesigner/canvaspane/panes/guide_pane.py`
- [x] `src/pacdesigner/app/main_window.py`
- [x] `src/pacdesigner/canvaspane/projection_builder.py`

#### Test Code Changes
- [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_walkbox_element.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_hotspot_element.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_navigation_element.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/panes/test_guide_pane.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/elements/test_player_element.py`
- [x] `tests/functional/unit/pacdesigner/app/test_main_window.py`
- [x] `tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`

### 3. Execution Log / Notes
- **WP1 Completed:** Implemented `WalkboxElement`, `HotspotElement` (with exit/regular color coding and walk-to target pins), and `NavigationPointElement` (spawn pins and entrance arrows). All unit tests passed (9/9) and preflight passed with 0 errors. Committed as `717b9da`.
- **WP2 Completed:** Implemented GuidePane anchor crosshair on `PlayerCharacterElement`, anchor crosshair + hatched obstacle footprint + animated idle frame + trajectory delegation on `DrawableElement`, registered `GuidePane` (Z=2) in `MainWindow`, and wired `guide_lines_visibility_changed` to `guide_pane.set_active()`. All targeted unit tests passed (20/20) and preflight passed cleanly. Committed as `6061b2f`.
- **WP3 Completed:** Integrated walkbox, hotspot, and navigation point projections into `SceneProjectionBuilder._populate_geometry_elements()`. Forwarded obstacle footprint and animation flags to `DrawableElement`. Decomposed layer visibility handlers to stay within complexity constraints. All targeted projection builder tests passed (6/6) and preflight passed cleanly. Committed as `31416b4`.
- **WP4 Completed:** Verified full Quality Gate. Resolved missing manifest in test fixture by providing standard LPC companion manifest `npc_sheet.json`. All 14 test and compliance suites passed cleanly under `run_qa.py`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit Tests:** `poetry run pytest tests/functional/unit/pacdesigner/canvaspane/` (166 passed in 2.78s)
- [x] **Spec Compliance:** `poetry run pytest -m spec_compliance` (11 passed in 3.46s)
- [x] **Static Code Analysis (Linting/Formatting/Types):** `poetry run python run_qa.py` (All checks passed in 101.23s)

### 2. Compliance Check
- [x] Hard module size limits strictly maintained (all files <= 400 LOC).
- [x] Bi-directional unit test path mirroring verified (`CDE-TST-001`).
- [x] Test coverage meets threshold requirements (>90%).

### 3. Test & Verification Output
```text
========================================================================
  Point & Click Adventure - FULL QA CHECK
========================================================================

========================================================================
  SUMMARY (101.23s elapsed)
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
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 18 user turns / 468 agent steps
- **Phases (Tools & Turns):** Prep: 138 tools (12 user turns) | Impl: 303 tools (6 user turns)
- **Orientation Overhead:** Impl Orient: 37 calls (before first code edit) | Prep Orient: 138 calls
- **Total Tool Invocations:** 441
- **Top Tools:** `view_file`: 225 (51.0%), `run_command`: 136 (30.8%), `replace_file_content`: 54 (12.2%), `list_dir`: 13 (2.9%), `write_to_file`: 10 (2.3%)
- **Code Churn:** +1537 / -749 lines (Net: +788, Total: 2286 across 21 files)
- **Read-to-Write Ratio:** 4.10 | **AST-to-View Ratio:** 0.09 | **Targeted Inspection Ratio:** 0.09

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots (>=4 views):**
  - `projection_builder.py` (37 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/projection_builder.py`
  - `DSN-CANVAS.md` (18 views): `c:/ieu/projects/pointAndClick/docs/product/specs/dsn/DSN-CANVAS.md`
  - `drawable_element.py` (14 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/drawable_element.py`
  - `main_window.py` (12 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/app/main_window.py`
  - `test_projection_builder.py` (10 views): `c:/ieu/projects/pointAndClick/tests/functional/unit/pacdesigner/canvaspane/test_projection_builder.py`
  - `manifest.py` (10 views): `c:/ieu/projects/pointAndClick/src/pacframework/rendering/animation/manifest.py`
  - `TASK-212-implement-guidepane-neutral-reference-guides-and-trajectories.md` (9 views): `c:/ieu/projects/pointAndClick/docs/engineering/tasks/active/TASK-212-implement-guidepane-neutral-reference-guides-and-trajectories.md`
  - `animated_sprite.py` (9 views): `c:/ieu/projects/pointAndClick/src/pacframework/rendering/drawables/animated_sprite.py`
  - `player_element.py` (8 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/player_element.py`
  - `hotspot_element.py` (8 views): `c:/ieu/projects/pointAndClick/src/pacdesigner/canvaspane/elements/hotspot_element.py`
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 Direct view_file calls on 'code_index.json' detected (1x). Use 'inspect_ast.py find <symbol>' instead of reading raw index JSON files.
- 💡 Frequent file inspection (37x on 'projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (18x on 'DSN-CANVAS.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (14x on 'drawable_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (12x on 'main_window.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (10x on 'test_projection_builder.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (10x on 'manifest.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'TASK-212-implement-guidepane-neutral-reference-guides-and-trajectories.md'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (9x on 'animated_sprite.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'player_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 Frequent file inspection (8x on 'hotspot_element.py'). Consider decomposing this module, caching symbol references, or creating a specialized index.
- 💡 High orientation overhead (37 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (27 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (13 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- None


## V. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-212-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in metadata.
- [ ] Move file to `docs/engineering/tasks/archive/` and commit to version control.
