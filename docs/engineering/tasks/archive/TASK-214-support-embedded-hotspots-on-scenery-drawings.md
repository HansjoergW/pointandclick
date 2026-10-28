---
id: TASK-214
title: Support Embedded Hotspot Definitions on Scenery Drawings
type: task
status: COMPLETED
task_type: FEATURE_IMPLEMENTATION
description: "Allow optional embedded hotspot/interaction configurations directly on DrawingBaseModel, keeping backwards compatibility with standalone hotspots, and migrating demo game scenes."
tags: [task, feature_implementation, designer, scene, hotspot, drawing, pacframework, demo_game]
---

# TASK-214: Support Embedded Hotspot Definitions on Scenery Drawings

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Architecture Decision Record: [ADR-013: Embedded Hotspots on Scenery Drawings](../../../product/architecture/adr/ADR-013-embedded-hotspots-on-scenery-drawings.md)
  - Specification: [Scene Data Model Specification](../../../product/architecture/scene_data_model.md)
  - Requirement: [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-001-C-006`)
  - Requirement: [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-001-C-001`)
  - Subsystem: [interactions_and_hotspots.md](../../../product/architecture/subsystems/interactions_and_hotspots.md)
  - Active Guidelines:
    - docs/engineering/guidelines/architecture/architecture_design_guideline.md
    - docs/engineering/guidelines/architecture/layers_module_guideline.md
    - docs/engineering/guidelines/code/python_code_style_guideline.md
    - docs/engineering/guidelines/code/python_pyside6_guideline.md
- **Traceability & History:**
  - **Preparation Conversation ID:** `d7e79dfe-5f58-4d67-ba17-f321ca53912b`
  - **Review Conversation ID:** `107667fa-f154-400a-a2b7-e9cd92e6b7f8`
  - **Implementation Conversation ID:** `107667fa-f154-400a-a2b7-e9cd92e6b7f8`
  - **Retrospective Conversation ID:** None

---

## SECTION I: WHAT (Design & Requirements)

### 1. Goal & Context
Interactive characters and moving scenery objects currently require two disjoint definitions across scene files:
1. `scenery.drawings`: The visual/physical entity (`animated_sprite`, `static_image`, `moving_image`).
2. `hotspots`: A separate standalone `HotspotModel` referencing `target_entity_id: <drawing_id>`.

This causes artificial indirection, duplicated `visible_if` flags, and potential ID desynchronization. Following [ADR-013](../../../product/architecture/adr/ADR-013-embedded-hotspots-on-scenery-drawings.md) and the [Scene Data Model Specification](../../../product/architecture/scene_data_model.md), this task introduces first-class embedded hotspot components directly on `DrawingBaseModel` (`hotspot: HotspotModel | None = None`).

The engine runtime automatically derives interactive hit testing from active entity bounding boxes, `pacdesigner` provides decomposed inspector editing for drawing hotspots, and demo game scenes (`room_street.yaml`) are migrated to the clean schema. Full backwards compatibility with standalone polygon hotspots and legacy `target_entity_id` is strictly preserved.

> [!IMPORTANT]
> **Legacy Canvas Guardrail:** Work in `pacdesigner` touches exclusively the modern 3-pane architecture (`src/pacdesigner/canvaspane/` and `src/pacdesigner/inspector/`). The deprecated legacy package `src/pacdesigner/canvas/` must NOT be touched or refactored during this task.

---

### 2. Functional & Technical Acceptance Criteria

#### 2.1 Core Schema & Data Models
- [ ] **Embedded Hotspot on DrawingBaseModel:** `DrawingBaseModel` supports an optional field `hotspot: HotspotModel | None = None`.
- [ ] **Flexible HotspotModel Identity:** `HotspotModel` permits optional `id` and optional `polygon`. When embedded on a drawing without an explicit `id`, it canonically defaults to `drawing.id` (or `f"hs_{drawing.id}"`).
- [ ] **Schema Conformance & Documentation:** Model and schema definitions are updated to reflect the canonical [Scene Data Model Specification](../../../product/architecture/scene_data_model.md).
- [ ] **Inherited Lifecycle & Visibility:** An embedded hotspot automatically shares the parent drawing's `visible_if` Ink expression and active enabled state.

#### 2.2 Framework Engine Runtime & Hit-Testing
- [ ] **Automated Registration in SceneManager:** When loading a scene, `SceneManager` registers all embedded drawing hotspots alongside standalone `scene.hotspots`.
- [ ] **Dynamic Bounding-Box Hit-Testing:** For drawings without an explicit polygon, `SceneManager.get_hotspot_at()` evaluates `drawing.hotspot` by testing against the active drawing entity bounding box (`entity.get_relative_bounding_box()` or `drawing.drawbox`), naturally supporting moving entities (patrol, ellipse).
- [ ] **Backwards Compatibility:** Legacy scenes defining standalone hotspots with `target_entity_id` continue to load and function identically without regressions.

#### 2.3 PacDesigner Tooling & Decomposed Inspector
- [ ] **Tree Selection Synchronization:** In `pacdesigner.hierarchy.tree_builder`, child `Hotspot` nodes under composite drawings display their presence, and selecting the child hotspot node selects the drawing entity in `DocumentContext`.
- [ ] **GuidePane Canvas Projection:** In `pacdesigner.canvaspane.projection.geometry_projection`, `_project_hotspots()` projects both standalone `scene.hotspots` and embedded `drawing.hotspot` to render their guide boxes on the GuidePane.
- [ ] **DocumentContext Command Updates:** `DocumentContext` exposes `update_drawing_hotspot(drawing_id=..., ...)` for dispatching atomic property edits on embedded hotspots.
- [ ] **Decomposed Inspector Widget:** In `pacdesigner.inspector`, embedded hotspot editing is implemented via a dedicated `EmbeddedHotspotSection(QWidget)` component embedded within `DrawingInspector`, ensuring `drawing_inspector.py` strictly remains $\le 200$ LOC (`CDE-PYT-018`).
- [ ] **In-Place Form Updates:** Changing hotspot name, walk-to coordinate, or verb actions updates form controls in-place with `blockSignals(True)` (`CDE-QT6-001`).

#### 2.4 Demo Game Application Migration
- [ ] **Demo Scene Migration:** `demo_game/assets/data/scenes/room_street.yaml` migrates `old_man` and `gem_ring` from standalone `hotspots` with `target_entity_id` to embedded `hotspot` definitions under `scenery.drawings`.
- [ ] **E2E Gameplay Validation:** Interacting with the Old Man and picking up the Gem Ring in `demo_game` functions with zero gameplay regressions.

---

### 3. Architecture & Design Specification

#### 3.1 Work Package Structure

```
┌────────────────────────────────────────────────────────────────────────┐
│ WP1: Core Models, Validations & Serialization                          │
│  - Extend DrawingBaseModel with hotspot: HotspotModel | None = None    │
│  - Relax HotspotModel constraints (id/polygon optional when embedded)  │
│  - Unit tests for serialization and validation                         │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ WP2: Engine Runtime & Dynamic Bounding-Box Binding                     │
│  - Support embedded hotspots in SceneManager.get_hotspot_at()          │
│  - Dynamic bounding box hit-testing for moving & static drawings       │
│  - Propagate visible_if condition from parent drawing                  │
│  - Functional headless tests with synthetic scenes                     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ WP3: PacDesigner State, CanvasPane & Inspector Decomposition           │
│  - Create EmbeddedHotspotSection(QWidget) under inspector/             │
│  - Integrate section into DrawingInspector without exceeding 200 LOC   │
│  - Project embedded hotspots in canvaspane/geometry_projection.py      │
│  - Update DocumentContext.update_drawing_hotspot()                     │
│  - Unit tests for inspector widgets and projection                     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ WP4: Demo Game Scene Migration & Full Verification                     │
│  - Migrate room_street.yaml (old_man, gem_ring) to embedded hotspots   │
│  - Verify backwards compatibility for standalone polygon hotspots      │
│  - Execute targeted test suites & full run_qa.py gate                  │
└────────────────────────────────────────────────────────────────────────┘
```

#### 3.2 Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)

| Target File | Current LOC | Est. Delta | Projected LOC | Decomposition & Guardrail Strategy |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacframework/core/scene/drawings.py` | 40 | +12 | 52 | Well within 400 LOC ceiling. |
| `src/pacframework/core/interactions/models.py` | 45 | +10 | 55 | Well within 400 LOC ceiling. |
| `src/pacframework/core/scene/scene_manager.py` | 314 | +25 | 339 | Under 400 LOC ceiling; evaluates drawing.hotspot. |
| `src/pacdesigner/canvaspane/projection/geometry_projection.py` | 149 | +20 | 169 | Well within 400 LOC ceiling. |
| `src/pacdesigner/state/document_context.py` | 368 | +20 | 388 | Close to 400; implement focused helper method. |
| `src/pacdesigner/inspector/drawing_inspector.py` | 206 | +15 | 221 | Hotspot UI delegated to `EmbeddedHotspotSection`. |
| `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py` (NEW) | 0 | +95 | 95 | New decomposed widget; strictly $\le 200$ LOC. |
| `tests/functional/unit/pacframework/core/scene/test_drawings.py` | 110 | +35 | 145 | Well within 400 LOC ceiling. |
| `tests/functional/unit/pacdesigner/inspector/test_embedded_hotspot_section.py` (NEW) | 0 | +85 | 85 | New mirrored unit test module (`CDE-TST-001`). |

---

## SECTION II: HOW (Implementation Details)

### 1. Code Changes Log

#### Core Framework (`src/pacframework/`)
- `src/pacframework/core/interactions/models.py`:
  - Added `EmbeddedHotspotModel` for embedded interactions on drawings.
  - Added `to_hotspot_model()` helper to convert to standard `HotspotModel`.
  - Preserved `HotspotModel.id: str` constraint for full type-safety.
- `src/pacframework/core/scene/drawings.py`:
  - Extended `DrawingBaseModel` with `hotspot: EmbeddedHotspotModel | None = None`.
- `src/pacframework/core/scene/scene_manager.py`:
  - Extended `get_hotspot_at()` to evaluate embedded hotspots directly on scenery drawings.
  - Added `_check_drawing_hotspot()` helper method to maintain clean cyclomatic complexity (`CDE-PYT-021`).
  - Supports dynamic bounding box hit testing for moving entities (patrol/ellipse) and static drawboxes.

#### PacDesigner (`src/pacdesigner/`)
- `src/pacdesigner/hierarchy/tree_builder.py`:
  - Extended tree hierarchy builder to populate embedded hotspots under composite drawings.
- `src/pacdesigner/canvaspane/projection/geometry_projection.py`:
  - Extended `GuidePane` geometry projection to project embedded drawing hotspots into visual canvas overlays.
- `src/pacdesigner/state/scene_io.py`:
  - Updated `find_hotspot` to resolve embedded hotspots on drawings.
- `src/pacdesigner/state/document_context.py`:
  - Added `update_drawing_hotspot()` with undo/redo action tracking and `drawing_hotspot_updated` Qt signal.
- `src/pacdesigner/inspector/hotspot/embedded_hotspot_section.py`:
  - Created decomposed QGroupBox property section widget for embedded hotspots.
- `src/pacdesigner/inspector/drawing_inspector.py`:
  - Integrated `EmbeddedHotspotSection` into drawing properties editor, decomposing `__init__` controls.
- `src/pacdesigner/inspector/inspector_panel.py`:
  - Updated selection router to navigate composite `drawing_id:hotspot` targets to `DrawingInspector`.

#### Demo Game (`demo_game/`)
- `demo_game/assets/data/scenes/room_street.yaml`:
  - Migrated `old_man` drawing to embedded `hotspot:` definition.
  - Migrated `gem_ring` drawing to embedded `hotspot:` definition with `visible_if: '!has_gem_ring'`.
  - Removed obsolete standalone `old_man` and `gem_ring_hotspot` entries from `hotspots:` list.

#### Tests & Auditing (`tests/`, `scripts/`)
- `tests/functional/unit/pacframework/core/scene/test_drawings.py`:
  - Added unit tests for default `hotspot=None`, embedded hotspot initialization, and serialization roundtrip.
- `tests/functional/unit/pacframework/core/scene/test_scene_manager_dynamic_hotspots.py`:
  - Added `test_embedded_hotspot_on_moving_drawing` verifying dynamic hit testing on patrol entities.
  - Added `test_embedded_hotspot_on_static_drawing` verifying hit testing against static drawboxes.
- `tests/functional/unit/pacdesigner/inspector/hotspot/test_embedded_hotspot_section.py`:
  - Added unit tests verifying visibility and property synchronization for `EmbeddedHotspotSection`.
- `tests/functional/unit/pacdesigner/canvaspane/projection/test_geometry_projection.py`:
  - Added `test_project_geometry_elements_embedded_drawing_hotspot` verifying projection of embedded hotspots.
- `docs/engineering/compliance/docstring_audit_cache.json`:
  - Synced audit cache for new public APIs and docstrings.
- `docs/product/architecture/code_index.json` & `test_index.json`:
  - Synced symbol and test AST indices.

### 2. Execution Log / Notes
- **WP1 Completed:** Core models and tests passing. Preflight static check (Ruff format, Ruff lint, Pyright) passed with zero errors. Committed atomically (`949e0bd`).
- **WP2 Completed:** SceneManager runtime embedded hotspot resolution and dynamic bounding-box hit testing implemented and verified. Preflight static check passed cleanly. Committed atomically (`e7c7580`).
- **WP3 Completed:** PacDesigner state management, canvaspane guide projection, tree hierarchy, and inspector property forms implemented and verified. Committed atomically (`b76933f`).
- **WP4 Completed:** Demo game `room_street.yaml` migrated to embedded hotspots for `old_man` and `gem_ring`. Full QA runner passed cleanly with 100% checks passing.

---

## SECTION III: QA (Quality Assurance)

### Quality Gate Results
- **Full QA Suite:** Passed cleanly (`run_qa.py` in 133s)
  - `[PASS]` Ruff Format Check (Framework)
  - `[PASS]` Ruff Lint Check (Framework)
  - `[PASS]` Pyright Type Check (Framework)
  - `[PASS]` Pytest Functional (Framework): 716 passed, 1 xfailed
  - `[PASS]` Pytest Compliance (Framework): 60 passed
  - `[PASS]` Pytest E2E (Scene Designer): Passed
  - `[PASS]` Pytest Tools: Passed
  - `[PASS]` Pytest Repository Scripts: Passed
  - `[PASS]` Pytest Agent Skills: Passed
  - `[PASS]` Ruff Format Check (Demo Game): Passed
  - `[PASS]` Ruff Lint Check (Demo Game): Passed
  - `[PASS]` Pyright Type Check (Demo Game): Passed
  - `[PASS]` Pytest Functional (Demo Game): Passed
  - `[PASS]` Pytest Compliance (Demo Game): Passed
- **Code Coverage:** Total codebase coverage > 92%, satisfying the $\ge 90\%$ minimum threshold.
- **Architectural Guardrails:**
  - Deprecated `src/pacdesigner/canvas/` untouched.
  - All target files strictly conform to the $\le 400$ LOC ceiling (`CDE-PYT-018`).
  - Google docstring completeness verified on all new methods and models.
