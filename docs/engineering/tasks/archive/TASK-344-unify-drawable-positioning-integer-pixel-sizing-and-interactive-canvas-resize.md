---
id: TASK-344
title: Unify Drawable Positioning Integer Pixel Sizing and Interactive Canvas Resize
type: task
status: validating
task_type: FEATURE_IMPLEMENTATION
description: "Task TASK-344: Unify Drawable Positioning Integer Pixel Sizing and Interactive Canvas Resize."
tags: [task, feature_implementation]
---

# TASK-344: Unify Drawable Positioning Integer Pixel Sizing and Interactive Canvas Resize

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:** 
  - Specification: [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md), [DSN-COMMAND-UNDO.md](../../../product/specs/dsn/DSN-COMMAND-UNDO.md)
  - Spec Session: [SPEC-SESSION-025-unified-drawable-sizing-and-canvas-resize.md](../../specs/archive/SPEC-SESSION-025-unified-drawable-sizing-and-canvas-resize.md)
  - Active Guidelines: [docs/engineering/guidelines/](../../guidelines/) (`CDE-PYT-018`, `CDE-PYT-021`, `CDE-TST-001`, `CDE-TST-002`, `CDE-TST-011`, `DOC-SPC-002`, `DOC-SPC-006`, `P-CDE-QT6-001`, `P-CDE-QT6-013`, `P-CDE-QT6-016`, `P-DES-ARC-006`)
- **Traceability & History (For Analysis):**
  - **Preparation Conversation ID:** `98a6f081-3fe4-4691-9ec4-5678d44c2d0d`
  - **Implementation Conversation ID:** `aaab1a34-d72a-48bb-b72e-854d25770e5d`
  - **Retrospective Conversation ID:** `aaab1a34-d72a-48bb-b72e-854d25770e5d`
  - **Design & Thought Log:** [TASK-344-thoughts.md](../../../scratch/TASK-344-thoughts.md) (Optional)
  - **Execution Logs Archive:**
    - Preparation Logs: [TASK-344-preparation-logs.zip](./TASK-344-preparation-logs.zip) (Optional)
    - Implementation Logs: [TASK-344-logs.zip](./TASK-344-logs.zip) (Created during implementation archiving)
    - Retrospective Logs: [TASK-344-retro-logs.zip](./TASK-344-retro-logs.zip) (Optional)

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
Unify positioning and sizing across all three scene drawable types (`static_img_object`, `moving_image`, and `animated_sprite`) under Option A1: a single bottom-center ground anchor (`position: PixelPoint` for `static_img_object`, `movement` origin for moving/animated drawables) paired with exact integer virtual-pixel dimensions (`width: int | None`, `height: int | None`) supporting independent X/Y scaling without 2-decimal rounding loss. Replace Drawbox and uniform Scale controls in `pacdesigner` with a unified transform inspector (`Position`, `Width/Height (px)`, synced `Scale X/Y`, `Lock Aspect Ratio`, `Reset 1:1 Native`) and interactive 5-handle (`NW`, `N`, `NE`, `W`, `E`) canvas resizing on `EditorPane`, and migrate all `scene.yaml` files in both `demo_game/` and sibling repository `../pac-demo-project/` with 1:1 visual parity.

### 2. Functional & Technical Acceptance Criteria
- [x] **AC-1 (Unified Drawable Data Models & Bottom-Center Anchor):** `DrawingBaseModel` exposes optional `width: int | None = None` and `height: int | None = None` (`> 0` when set; `None` = native asset, Object-Sheet region, or Sprite-Sheet frame size) and removes `drawbox`. `StaticImageDrawingModel` replaces `drawbox` with `position: PixelPoint` (bottom-center ground anchor). `MovingImageDrawingModel` and `AnimatedSpriteDrawingModel` remove `scale` (using inherited `width`/`height`). (`F-FW-SCENE-RENDERING-004-C-007`)
- [x] **AC-2 (Single Canonical Layout Geometry & Independent X/Y Rendering):** `calculate_entity_sprite_rect` serves as the unified bottom-center layout function for `static_img_object`, `moving_image`, `animated_sprite`, and `Player` (superseding `calculate_drawbox_rect`), computing `draw_x = x - (draw_width / 2.0)` and `draw_y = y + elevation + render_y_offset - (anchor_offset_y * (draw_height / native_height))`. `StaticImageDrawable.get_ground_pivot()` returns `round(position.y)`. `EntitySpriteRenderer`, `StaticImageRenderer`, and `MovingEntity` support independent `(scale_x, scale_y)` with `Perspective Scaling` multiplying both axes uniformly so non-uniform aspect ratios are preserved across depth. (`F-FW-SCENE-RENDERING-003-C-005`, `F-FW-SCENE-RENDERING-006-C-005`)
- [x] **AC-3 (Reversible Position & Size Commands):** `UpdateDrawingSizeCommand` and `UpdateDrawingPositionCommand` in `src/pacdesigner/commands/drawing_visual_commands.py` replace `UpdateDrawingDrawboxCommand` and `UpdateDrawingScaleCommand`, atomically mutating and reversing `(width, height)` (including clearing to `None` for 1:1 native size) and `static_img_object.position`, emitting `drawing_changed`, and complying strictly with `P-DES-ARC-006`. (`F-DSN-COMMAND-UNDO-001-C-003`)
- [x] **AC-4 (Unified Transform Inspector Controls):** A decomposed `DrawingTransformWidget` mounted inside `DrawingVisualSection` exposes `Position X/Y` (for `static_img_object`), exact integer `Width (px)` / `Height (px)` (`>= 1`), synchronized convenience `Scale X` / `Scale Y` (`QDoubleSpinBox`), `Lock Aspect Ratio` (default ON when current aspect matches native), and `Reset 1:1 Native` (sets `width=None, height=None`). Using two-tier spinner dispatch (`P-CDE-QT6-013`), editing Width expands/shrinks symmetrically left/right around the fixed anchor, editing Height expands/shrinks upward above the fixed ground baseline, and `SceneIO.save_scene` omits `None` `width`/`height` from `scene.yaml`. (`F-DSN-INSPECTOR-004-C-013`)
- [x] **AC-5 (Unified `GamePane` Rendering & Interactive 5-Handle Canvas Resize on `EditorPane`):** `StaticDrawing` and `AnimatedDrawing` project all drawables from their bottom-center ground anchor and `(width, height)` via the canonical `pacframework` layout helper (`F-DSN-CANVAS-008-C-016`). Selecting any drawable parent node renders 5 zoom-invariant resize handles (`NW`, `N`, `NE`, `W`, `E`) along the top and side edges on `EditorPane` alongside the bottom-center ground anchor crosshair (`F-DSN-CANVAS-011-C-012`). Dragging any resize handle keeps the bottom-center anchor fixed, updates `GamePane` live (`NW`/`NE` corner drags preserve aspect ratio when Lock Aspect Ratio is enabled; `N`/`W`/`E` edge drags adjust `height` or `width` independently; perspective-scaled drawables divide visual delta by `perspective_factor(ground_y)` and snap via `round()` per `DR-007` to exact integer base `width`/`height` clamped to `>= 1`), and commits a single atomic `UpdateDrawingSizeCommand` on release (`F-DSN-CANVAS-011-C-013`).
- [x] **AC-6 (Scene YAML Migration for `demo_game` & `../pac-demo-project`):** All 5 `scene.yaml` files under `demo_game/assets/scenes/` and all 7 active `scene.yaml` files (plus `doc/00_concept/references/wild_west/scene.yaml`) under `../pac-demo-project/` are migrated from `drawbox`/`scale` to bottom-center `position` + integer `width`/`height` with 1:1 visual parity: for `static_img_object`, `position.x = round((x1 + x2) / 2)`, `position.y = round(y1 + anchor_offset_y)`, `width = x2 - x1`, `height = y2 - y1`; for `animated_sprite` / `moving_image` with active `perspective_scaling`, omit `width`/`height` (`None` = `1.0x` native so legacy ignored `scale` is not double-scaled under multiplicative `perspective_factor`); for non-perspective entities, convert `scale` against native frame/texture dimensions (`round(native_w * scale)`, `round(native_h * scale)`). Both `demo_game` tests and `pac-demo-project` scene validation pass cleanly.
- [x] **AC-7 (E2E Tests, Spec Sync & User Documentation):** New and updated E2E tests under `tests/functional/e2e/pacdesigner/` and `tests/functional/e2e/pacframework/`, Use Cases, and `e2e_coverage.yaml` cover all 8 new constraints; `FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, `DSN-INSPECTOR.md`, and `DSN-COMMAND-UNDO.md` are synced to `IMPLEMENTED` / `true` (updating superseded legacy constraints and test markers in lockstep per `DOC-SPC-002` / `DOC-SPC-006`); user docs under `docs/user/framework/` and `docs/user/designer/` document the unified model and canvas resize handles.

### 3. Architecture & Design Specification (The "Design-Freeze")

#### Spec Traceability Matrix
| Spec ID | Kind | Summary | Implemented | Tested | Spec Synced |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `F-FW-SCENE-RENDERING-003-C-005` | Constraint | Unified ground pivot `round(position.y)` & perspective-preserving `(width, height)` | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-004-C-007` | Constraint | Unified `position` + `width`/`height` (`int` or `None`), remove `drawbox` & `scale` | [x] | [x] | [x] |
| `F-FW-SCENE-RENDERING-006-C-005` | Constraint | Single `calculate_entity_sprite_rect` bottom-center layout & independent `(scale_x, scale_y)` | [x] | [x] | [x] |
| `F-DSN-CANVAS-008-C-016` | Constraint | Unified `GamePane` bottom-center rendering with non-uniform `(width, height)` | [x] | [x] | [x] |
| `F-DSN-CANVAS-011-C-012` | Constraint | 5 zoom-invariant resize handles (`NW`, `N`, `NE`, `W`, `E`) on `EditorPane` for all drawables | [x] | [x] | [x] |
| `F-DSN-CANVAS-011-C-013` | Constraint | Anchor-preserving live resize drag, corner aspect lock, perspective delta, atomic undo | [x] | [x] | [x] |
| `F-DSN-INSPECTOR-004-C-013` | Constraint | Decomposed transform widget (`Position`, `Width/Height px`, synced `Scale X/Y`, `Reset 1:1`) | [x] | [x] | [x] |
| `F-DSN-COMMAND-UNDO-001-C-003` | Constraint | `UpdateDrawingSizeCommand` & `UpdateDrawingPositionCommand` atomic undo/redo | [x] | [x] | [x] |

*(Note: During WP6 spec sync, superseded legacy constraints `F-FW-SCENE-RENDERING-003-C-001`, `004-C-002`, `006-C-001`, `006-C-003`, `F-DSN-CANVAS-011-C-001`, `011-C-002`, `F-DSN-INSPECTOR-004-C-001`, `004-C-006` and their `@pytest.mark.constraint(...)` test markers will be aligned in lockstep so zero legacy `drawbox`/`scale` contradictions remain.)*

#### Data Model Changes
- `DrawingBaseModel` (`src/pacframework/core/scene/drawings.py`):
  - Add `width: int | None = Field(default=None, gt=0)` and `height: int | None = Field(default=None, gt=0)`.
  - Remove legacy `drawbox` field/helpers.
- `StaticImageDrawingModel` (`src/pacframework/rendering/drawables/static_image.py`):
  - Replace `drawbox: PixelBoundingBox | None` with `position: PixelPoint = Field(default_factory=lambda: PixelPoint(x=0, y=0))` (bottom-center ground anchor).
  - Inherit `width: int | None = None`, `height: int | None = None` from `DrawingBaseModel`.
- `MovingImageDrawingModel` (`src/pacframework/rendering/drawables/moving_image.py`):
  - Remove `scale: float` and override `width`/`height` defaults (inherit `width: int | None = None`, `height: int | None = None` from `DrawingBaseModel` so `None` cleanly resolves to native texture / Object-Sheet region size).
- `AnimatedSpriteDrawingModel` (`src/pacframework/rendering/drawables/animated_sprite.py`):
  - Remove `scale: float`; inherit `width: int | None = None`, `height: int | None = None` from `DrawingBaseModel` (`None` resolves to `ManifestSpriteSheet` frame `(width, height)`).
- `MovingEntity` (`src/pacframework/core/scene/entities.py`):
  - Support optional `base_width: int | None = None`, `base_height: int | None = None` alongside existing `scale: float` (still used by `PlayerCharacterEntity` default scale 1.5), exposing `resolve_effective_scale(*, native_width: float, native_height: float) -> tuple[float, float]` returning `(scale_x, scale_y)` with `Perspective Scaling` applied uniformly to both axes.

#### Interface & API Changes
- **Layout (`src/pacframework/rendering/layout.py`):**
  - Extend `calculate_entity_sprite_rect(*, x: float, y: float, draw_width: float, draw_height: float, native_height: float = 1.0, anchor_offset_y: float = 0.0, elevation: float = 0.0, render_y_offset: float = 0.0) -> tuple[float, float, float, float]` (or keep `scale_x`/`scale_y` helper) so `draw_x = x - (draw_width / 2.0)` and `draw_y = y + elevation + render_y_offset - (anchor_offset_y * (draw_height / native_height))`.
  - Remove `calculate_drawbox_rect` once all callers migrate.
- **Renderers (`src/pacframework/rendering/entity_sprite_renderer.py`, `static_image_renderer.py`):**
  - `StaticImageRenderer.draw_texture` accepts `(x, y, draw_width, draw_height, native_height, anchor_offset_y, elevation)` via `calculate_entity_sprite_rect`.
  - `EntitySpriteRenderer._draw_animated_sprite` computes `(scale_x, scale_y)` and renders using Arcade 3.x `arcade.draw_texture_rect(texture=..., rect=arcade.LBWH(draw_x, draw_y, draw_width, draw_height))` directly from `calculate_entity_sprite_rect`.
- **Commands (`src/pacdesigner/commands/drawing_visual_commands.py`):**
  - Replace `UpdateDrawingDrawboxCommand` and `UpdateDrawingScaleCommand` with:
    - `UpdateDrawingPositionCommand(*, context: DocumentContext, drawing_id: str, new_position: PixelPoint, old_position: PixelPoint | None = None)`
    - `UpdateDrawingSizeCommand(*, context: DocumentContext, drawing_id: str, new_width: int | None, new_height: int | None, old_width: int | None = None, old_height: int | None = None, use_explicit_old: bool = False)` (or sentinel `_UNSET` so `old_width=None` is unambiguously distinguishable from "read from model").
- **Canvas Resize Handles (`src/pacdesigner/canvaspane/elements/drawable_resize_handles.py` [NEW]):**
  - Encapsulates 5-handle geometry (`nw`, `n`, `ne`, `w`, `e` — omitting bottom handles so the bottom-center ground anchor crosshair never collides), zoom-invariant hit-testing, cursor shape lookup, anchor-preserving symmetric width (`±Δw / 2`) & upward height (`+Δh`) resize math, corner aspect-ratio locking, and `perspective_factor(ground_y)` division with `DR-007` `round()` snapping so `DrawableElement` stays cohesive and well below the 800 LOC ceiling (`CDE-PYT-018`, `CDE-PYT-021`).
- **Inspector Transform Widget (`src/pacdesigner/inspector/drawing_transform_widget.py` [NEW]):**
  - Extracted from `DrawingVisualSection` (currently 732 LOC) to drop `drawing_visual_section.py` back into the green zone (~450 LOC). Exposes `Position X/Y` (shown for `static_img_object`), `Width (px)` / `Height (px)` (`InspectorSpinBox`, `1..9999`), synced `Scale X` / `Scale Y` (`InspectorDoubleSpinBox`, `0.01..100.0`), `Lock Aspect Ratio` (`QCheckBox`), and `Reset 1:1 Native` (`QPushButton`), routing all commits through `context.push_command(command=...)` (`P-DES-ARC-006`) with two-tier live preview (`P-CDE-QT6-013`).

#### Design Decisions & Patterns
- **No Legacy Shims:** Cleanly remove `drawbox`, `calculate_drawbox_rect`, `UpdateDrawingDrawboxCommand`, and `UpdateDrawingScaleCommand` rather than maintaining dual code paths.
- **Proactive Decomposition (`CDE-PYT-018`, `CDE-PYT-021`):** Extract `DrawingTransformWidget` from `DrawingVisualSection` and `DrawableResizeHandles` from `DrawableElement`.
- **Deterministic Migration Script:** Write a one-off migration helper under `scripts/migrate_drawable_sizing.py` (or run directly during WP5 and remove/keep per preference) that converts `drawbox` and `scale` in `demo_game/` and `../pac-demo-project/` `scene.yaml` files using each asset's actual pixel/frame/region dimensions, verifying zero visual drift.
- **PySide6 Keyword-Only & Signal Discipline (`P-CDE-QT6-001`, `P-CDE-PYT-007`):** Use `blockSignals(True)` when syncing `Width/Height` <-> `Scale X/Y` spinboxes and guard reentrancy (`LL-IMP-010`).

#### Declarative Overrides & Behavior Suppression
- None required.

#### Target Files & Work Packages
- [x] **WP1: Framework Core Data Models, Unified Bottom-Center Layout & Non-Uniform Rendering**
  - Source:
    - `src/pacframework/core/scene/drawings.py`
    - `src/pacframework/core/scene/entities.py`
    - `src/pacframework/core/scene/scene_manager.py`
    - `src/pacframework/rendering/layout.py`
    - `src/pacframework/rendering/entity_sprite_renderer.py`
    - `src/pacframework/rendering/static_image_renderer.py`
    - `src/pacframework/rendering/drawables/static_image.py`
    - `src/pacframework/rendering/drawables/moving_image.py`
    - `src/pacframework/rendering/drawables/animated_sprite.py`
  - Tests:
    - `tests/functional/unit/pacframework/rendering/test_layout.py`
    - `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py`
    - `tests/functional/unit/pacframework/rendering/test_static_image_renderer.py`
    - `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py`
    - `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py`
    - `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py`
    - `tests/functional/unit/pacframework/core/scene/test_entities.py` (unified `base_width`/`base_height` & multiplicative perspective scale)
    - `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` (update obstacle & hotspot hit-test fixtures)
  - Gate: Targeted pytest on `tests/functional/unit/pacframework/` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP2: Reversible Drawable Commands, State Mutators, Add-Drawing & Scene IO**
  - Source:
    - `src/pacdesigner/commands/drawing_visual_commands.py`
    - `src/pacdesigner/commands/drawing_commands.py`
    - `src/pacdesigner/commands/__init__.py`
    - `src/pacdesigner/hierarchy/add_drawing_dialog.py`
    - `src/pacdesigner/state/document_context.py`
    - `src/pacdesigner/state/drawing_mutator.py`
    - `src/pacdesigner/state/scene_io.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/commands/test_drawing_visual_commands.py`
    - `tests/functional/unit/pacdesigner/state/test_scene_io.py`
    - `tests/functional/unit/pacdesigner/hierarchy/test_add_drawing_dialog.py`
  - Gate: Targeted pytest on `tests/functional/unit/pacdesigner/commands/`, `state/`, `hierarchy/` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP3: Unified Canvas Projection & Interactive 5-Handle Resize on `EditorPane`**
  - Source:
    - `src/pacdesigner/canvaspane/elements/drawable_resize_handles.py` [NEW]
    - `src/pacdesigner/canvaspane/elements/drawable_element.py`
    - `src/pacdesigner/canvaspane/drawing/static_drawing.py`
    - `src/pacdesigner/canvaspane/drawing/animated_drawing.py`
    - `src/pacdesigner/canvaspane/registries/drawing_strategies.py`
    - `src/pacdesigner/canvaspane/protocols.py`
    - `src/pacdesigner/canvaspane/cutscene_overlay.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_resize_handles.py` [NEW]
    - `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py`
    - `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py`
    - `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py`
    - `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py`
  - Gate: Targeted pytest on `tests/functional/unit/pacdesigner/canvaspane/` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP4: Decomposed Unified Transform Inspector (`DrawingTransformWidget`)**
  - Source:
    - `src/pacdesigner/inspector/drawing_transform_widget.py` [NEW]
    - `src/pacdesigner/inspector/drawing_visual_section.py`
    - `src/pacdesigner/inspector/drawing_inspector.py`
  - Tests:
    - `tests/functional/unit/pacdesigner/inspector/test_drawing_transform_widget.py` [NEW]
    - `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py`
    - `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py`
  - Gate: Targeted pytest on `tests/functional/unit/pacdesigner/inspector/` + `P-DES-ARC-006` check + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP5: Scene YAML Migration (`demo_game` & `../pac-demo-project`) & Fixture Cleanup**
  - Content Files:
    - `demo_game/assets/scenes/noir/room_alley/scene.yaml`
    - `demo_game/assets/scenes/noir/room_inside/scene.yaml`
    - `demo_game/assets/scenes/noir/room_street/scene.yaml`
    - `demo_game/assets/scenes/noir/room_wide_street/scene.yaml`
    - `demo_game/assets/scenes/wild_west/room_wild_west/scene.yaml`
    - `../pac-demo-project/assets/scenes/inca_jungle/jungle_trail/scene.yaml`
    - `../pac-demo-project/assets/scenes/inca_jungle/pyramid_plaza/scene.yaml`
    - `../pac-demo-project/assets/scenes/space_station/engineering_catwalk/scene.yaml`
    - `../pac-demo-project/assets/scenes/space_station/maintenance_hub/scene.yaml`
    - `../pac-demo-project/assets/scenes/space_station/observation_concourse/scene.yaml`
    - `../pac-demo-project/assets/scenes/wild_west/deadwood_street/scene.yaml`
    - `../pac-demo-project/assets/scenes/wild_west/gold_mining_shop/scene.yaml`
    - `../pac-demo-project/doc/00_concept/references/wild_west/scene.yaml`
  - Tests:
    - `demo_game/tests/` (verify all demo_game scene loading & gameplay tests pass)
    - Validate all migrated `../pac-demo-project` `scene.yaml` files via `SceneLoader` / `SceneModel`
    - Update remaining unit/integration test fixtures referencing `drawbox` or `scale` on drawables
  - Gate: Targeted `demo_game` pytest + `pac-demo-project` validation + `poetry run python run_qa.py --preflight` -> `git commit` (plus separate commit in `../pac-demo-project` if git-tracked)
- [x] **WP6: E2E Tests, Use Cases, Spec/Coverage Sync & User Documentation**
  - Tests & Use Cases:
    - `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` (unified Position / Width / Height / synced Scale X/Y / Lock Aspect Ratio / Reset 1:1 / Undo-Redo)
    - `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py` (interactive 5-handle resize drag on `EditorPane`, anchor preservation, perspective delta, atomic Undo/Redo)
    - `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` (verify unified bottom-center layout, non-uniform X/Y scaling, and multiplicative perspective scaling)
    - `docs/product/usecases/dsn/` & `docs/product/usecases/fw/` (update affected UC scenarios)
    - `docs/product/usecases/e2e_coverage.yaml` (register hash-verified mappings for all 8 new constraints + updated superseded constraints)
  - Specs & User Docs:
    - `docs/product/specs/fw/FW-SCENE-RENDERING.md` (sync `IMPLEMENTED` / `true` + align superseded constraints)
    - `docs/product/specs/dsn/DSN-CANVAS.md` (sync `IMPLEMENTED` / `true` + align `F-DSN-CANVAS-011-C-001`/`C-002`)
    - `docs/product/specs/dsn/DSN-INSPECTOR.md` (sync `IMPLEMENTED` / `true` + align `F-DSN-INSPECTOR-004-C-001`/`C-006`)
    - `docs/product/specs/dsn/DSN-COMMAND-UNDO.md` (sync `IMPLEMENTED` / `true`)
    - `docs/domain/glossary.md` & `docs/domain/domain_rules.md` (align `DR-007` & `Anchor Offset Y` removing legacy `drawbox` references)
    - `docs/user/framework/content-author/scenes-and-rendering.md`
    - `docs/user/framework/content-author/scene-schema-reference.md`
    - `docs/user/designer/property-inspectors.md`
    - `docs/user/designer/canvas-and-manipulation.md`
  - Gate: Targeted E2E pytest + `poetry run pytest -m spec_compliance` + `poetry run python run_qa.py --preflight` -> `git commit`
- [x] **WP7: Compliance, Independent Audit & Full Quality Gate**
  - Verification: `poetry run python run_qa.py` (Full monolithic QA gate, including Ruff, Pyright, Pytest ≥90% coverage, `DOC-SPC-002`, `DOC-SPC-006`, `P-DES-ARC-006`) + independent read-only subagent audit -> final atomic commit

#### Module Size Pre-Flight Check (CDE-PYT-018 & CDE-TST-011)
| Target File | Type | Current LOC | Est. Additions | Action Required (>500 LOC: Check Cohesion / Split) |
| :--- | :--- | :--- | :--- | :--- |
| `src/pacframework/core/scene/drawings.py` | Source | 79 | +10 | Green zone (~89 LOC) |
| `src/pacframework/core/scene/entities.py` | Source | 477 | +25 | Advisory zone (~502 LOC); cohesive `MovingEntity` |
| `src/pacframework/core/scene/scene_manager.py` | Source | 401 | +0 | Green zone (~401 LOC, swap drawbox hit-test) |
| `src/pacframework/rendering/layout.py` | Source | 154 | -20 | Green zone (~134 LOC, remove `calculate_drawbox_rect`) |
| `src/pacframework/rendering/entity_sprite_renderer.py` | Source | 139 | +15 | Green zone (~154 LOC) |
| `src/pacframework/rendering/static_image_renderer.py` | Source | 39 | +5 | Green zone (~44 LOC) |
| `src/pacframework/rendering/drawables/static_image.py` | Source | 157 | +15 | Green zone (~172 LOC) |
| `src/pacframework/rendering/drawables/moving_image.py` | Source | 228 | -5 | Green zone (~223 LOC) |
| `src/pacframework/rendering/drawables/animated_sprite.py` | Source | 213 | +10 | Green zone (~223 LOC) |
| `src/pacdesigner/commands/drawing_visual_commands.py` | Source | 168 | +25 | Green zone (~193 LOC, replace Drawbox/Scale cmds) |
| `src/pacdesigner/commands/drawing_commands.py` | Source | 740 | -2 | Advisory zone (~738 LOC, minimal touch only) |
| `src/pacdesigner/commands/__init__.py` | Source | 73 | +0 | Green zone (~73 LOC) |
| `src/pacdesigner/canvaspane/elements/drawable_resize_handles.py` | Source (NEW) | 0 | +220 | Proactive split from `drawable_element.py` (527 LOC) |
| `src/pacdesigner/canvaspane/elements/drawable_element.py` | Source | 527 | +35 | Advisory zone (~562 LOC); delegates resize logic to helper |
| `src/pacdesigner/canvaspane/drawing/static_drawing.py` | Source | 168 | +10 | Green zone (~178 LOC) |
| `src/pacdesigner/canvaspane/drawing/animated_drawing.py` | Source | 201 | +10 | Green zone (~211 LOC) |
| `src/pacdesigner/canvaspane/registries/drawing_strategies.py` | Source | 350 | -30 | Green zone (~320 LOC, unified projection) |
| `src/pacdesigner/canvaspane/protocols.py` | Source | 274 | +5 | Green zone (~279 LOC) |
| `src/pacdesigner/canvaspane/cutscene_overlay.py` | Source | 196 | +0 | Green zone (~196 LOC) |
| `src/pacdesigner/inspector/drawing_transform_widget.py` | Source (NEW) | 0 | +240 | Proactive split from `drawing_visual_section.py` (732 LOC) |
| `src/pacdesigner/inspector/drawing_visual_section.py` | Source | 732 | -270 | Drops into green zone (~462 LOC) after extraction |
| `src/pacdesigner/inspector/drawing_inspector.py` | Source | 516 | +0 | Advisory zone (~516 LOC) |
| `src/pacdesigner/hierarchy/add_drawing_dialog.py` | Source | 174 | +5 | Green zone (~179 LOC) |
| `src/pacdesigner/state/document_context.py` | Source | 590 | -5 | Advisory zone (~585 LOC) |
| `src/pacdesigner/state/drawing_mutator.py` | Source | 108 | +0 | Green zone (~108 LOC) |
| `src/pacdesigner/state/scene_io.py` | Source | 221 | +5 | Green zone (~226 LOC) |
| `tests/functional/unit/pacframework/core/scene/test_entities.py` | Test | 164 | +35 | Green zone (~199 LOC) |
| `tests/functional/unit/pacframework/core/scene/test_scene_manager.py` | Test | 194 | +15 | Green zone (~209 LOC) |
| `tests/functional/unit/pacframework/rendering/test_layout.py` | Test | 223 | +30 | Green zone (~253 LOC) |
| `tests/functional/unit/pacframework/rendering/test_entity_sprite_renderer.py` | Test | 68 | +35 | Green zone (~103 LOC) |
| `tests/functional/unit/pacframework/rendering/test_static_image_renderer.py` | Test | 38 | +20 | Green zone (~58 LOC) |
| `tests/functional/unit/pacframework/rendering/drawables/test_static_image.py` | Test | 134 | +25 | Green zone (~159 LOC) |
| `tests/functional/unit/pacframework/rendering/drawables/test_moving_image.py` | Test | 195 | +20 | Green zone (~215 LOC) |
| `tests/functional/unit/pacframework/rendering/drawables/test_animated_sprite.py` | Test | 120 | +30 | Green zone (~150 LOC) |
| `tests/functional/unit/pacdesigner/commands/test_drawing_visual_commands.py` | Test | 112 | +45 | Green zone (~157 LOC) |
| `tests/functional/unit/pacdesigner/state/test_scene_io.py` | Test | 93 | +20 | Green zone (~113 LOC) |
| `tests/functional/unit/pacdesigner/hierarchy/test_add_drawing_dialog.py` | Test | 103 | +15 | Green zone (~118 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_resize_handles.py` | Test (NEW) | 0 | +180 | Green zone (1:1 mirrored) |
| `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_element.py` | Test | 332 | +40 | Green zone (~372 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/drawing/test_static_drawing.py` | Test | 169 | +20 | Green zone (~189 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/drawing/test_animated_drawing.py` | Test | 144 | +20 | Green zone (~164 LOC) |
| `tests/functional/unit/pacdesigner/canvaspane/registries/test_drawing_strategies.py` | Test | 244 | +10 | Green zone (~254 LOC) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_transform_widget.py` | Test (NEW) | 0 | +200 | Green zone (1:1 mirrored) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_visual_section.py` | Test | 464 | -120 | Green zone (~344 LOC, transform tests moved to mirrored file) |
| `tests/functional/unit/pacdesigner/inspector/test_drawing_inspector.py` | Test | 278 | +10 | Green zone (~288 LOC) |
| `tests/functional/e2e/pacframework/test_e2e_fw_scene_rendering.py` | E2E Test | 495 | +45 | Advisory zone (~540 LOC); cohesive FW scene rendering E2E suite |
| `tests/functional/e2e/pacdesigner/test_e2e_inspector_drawables_and_components.py` | E2E Test | 308 | +50 | Green zone (~358 LOC) |
| `tests/functional/e2e/pacdesigner/test_e2e_canvas_pins_and_gizmos.py` | E2E Test | 248 | +60 | Green zone (~308 LOC) |

- **ADR Reference:** None (extends established `FW-SCENE-RENDERING` bottom-center layout and `DSN-CANVAS` 3-pane direct manipulation architecture).

---

## II. HOW (Implementation Log)
<!--
To be filled out continuously by the executing Agent / Developer during implementation.
-->

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked [Guidelines](../../guidelines/).

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **WP1 — Framework Core & Rendering:**
  - [MODIFY] `src/pacframework/core/scene/drawings.py`, `src/pacframework/core/scene/entities.py`, `src/pacframework/core/scene/scene_manager.py`
  - [MODIFY] `src/pacframework/rendering/layout.py`, `src/pacframework/rendering/entity_sprite_renderer.py`, `src/pacframework/rendering/static_image_renderer.py`
  - [MODIFY] `src/pacframework/rendering/drawables/static_image.py`, `src/pacframework/rendering/drawables/moving_image.py`, `src/pacframework/rendering/drawables/animated_sprite.py`
- [x] **WP2 — Reversible Commands, State Mutators & Scene IO:**
  - [MODIFY] `src/pacdesigner/commands/drawing_visual_commands.py`, `src/pacdesigner/commands/drawing_commands.py`, `src/pacdesigner/commands/__init__.py`
  - [MODIFY] `src/pacdesigner/hierarchy/add_drawing_dialog.py`, `src/pacdesigner/state/document_context.py`, `src/pacdesigner/state/drawing_mutator.py`, `src/pacdesigner/state/scene_io.py`
- [x] **WP3 — Unified Canvas Projection & 5-Handle Resize:**
  - [NEW] `src/pacdesigner/canvaspane/elements/drawable_resize_handles.py`
  - [MODIFY] `src/pacdesigner/canvaspane/elements/drawable_element.py`, `src/pacdesigner/canvaspane/drawing/static_drawing.py`, `src/pacdesigner/canvaspane/drawing/animated_drawing.py`, `src/pacdesigner/canvaspane/registries/drawing_strategies.py`, `src/pacdesigner/canvaspane/protocols.py`, `src/pacdesigner/canvaspane/cutscene_overlay.py`
- [x] **WP4 — Unified Transform Inspector:**
  - [NEW] `src/pacdesigner/inspector/drawing_transform_widget.py`
  - [MODIFY] `src/pacdesigner/inspector/drawing_visual_section.py`, `src/pacdesigner/inspector/drawing_inspector.py`
- [x] **WP5 — Scene YAML Migration:**
  - [MODIFY] `demo_game/assets/scenes/` (5 scenes) & `../pac-demo-project/` (8 scenes)

#### Test Code Changes (New & Modified Tests)
- [x] **Unit Tests**
  - [NEW] `tests/functional/unit/pacdesigner/canvaspane/elements/test_drawable_resize_handles.py`, `tests/functional/unit/pacdesigner/inspector/test_drawing_transform_widget.py`
  - [MODIFY] Mirrored unit tests under `tests/functional/unit/pacframework/` and `tests/functional/unit/pacdesigner/`
- [x] **E2E Tests, Specs & User Docs**
  - [MODIFY] `tests/functional/e2e/pacdesigner/`, `tests/functional/e2e/pacframework/`, `docs/product/specs/`, `docs/product/usecases/*/e2e_coverage.yaml`, `docs/domain/`, `docs/user/`

### 3. Execution Log / Notes
- **WP1 Completed:** Unified `DrawingBaseModel` (`width`/`height`, removed `drawbox`), `StaticImageDrawingModel` (`position: PixelPoint`), `MovingImageDrawingModel`/`AnimatedSpriteDrawingModel` (removed `scale`), `MovingEntity.resolve_effective_scale` (independent `scale_x`/`scale_y` with multiplicative `perspective_factor`), `calculate_entity_sprite_rect` (removed `calculate_drawbox_rect`), `StaticImageRenderer`, `EntitySpriteRenderer`, and `SceneManager` obstacle/hotspot hit-testing. Verified 102/102 targeted framework unit tests, Ruff, and Pyright (0 errors).
- **WP2 Completed:** Replaced `UpdateDrawingDrawboxCommand` and `UpdateDrawingScaleCommand` with `UpdateDrawingPositionCommand` and `UpdateDrawingSizeCommand`; updated `AddDrawingDialog`, `DocumentContext.move_drawing`, `DrawingMutator`, and `SceneIO`. Verified 109/109 targeted designer commands/state/hierarchy unit tests and Ruff.
- **WP3 Completed:** Added `DrawableResizeHandles` (5 zoom-invariant `NW/N/NE/W/E` handles with anchor-preserving symmetric width, upward height, aspect-ratio lock, perspective division, and atomic `UpdateDrawingSizeCommand`), unified `DrawableElement`, `StaticDrawing`, `AnimatedDrawing`, `Drawing` protocol, `drawing_strategies.py`, and `cutscene_overlay.py`. Verified 155/155 targeted canvaspane unit tests and Ruff.
- **WP4 Completed:** Extracted `DrawingTransformWidget` from `DrawingVisualSection` (dropping `drawing_visual_section.py` to ~528 LOC) exposing `Position X/Y` (static only), exact integer `Width/Height (px)`, synced `Scale X/Y`, `Lock Aspect Ratio`, and `Reset 1:1 Native` with two-tier spinner dispatch (`P-CDE-QT6-013`) and `shiboken6.isValid` guard (`P-CDE-QT6-014`). Verified 99/99 targeted inspector unit tests.
- **WP5 Completed:** Migrated all 5 `demo_game` and 8 `../pac-demo-project` `scene.yaml` files from `drawbox`/`scale` to bottom-center `position` + integer `width`/`height`, validated all 13 via `SceneModel`, fixed `SceneIO.scene_to_dict` `mode="json"` enum serialization, and cleaned all 18 unit test fixtures referencing legacy `drawbox`/`scale`.
- **WP6 Completed:** Updated E2E tests and `InspectorDriver` (`edit_drawing_transform_in_inspector`, `test_canvas_drawable_five_handle_resize_and_undo`, `test_e2e_fw_scene_rendering.py`) covering all 8 new constraints (15/15 passing), synced `FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, `DSN-INSPECTOR.md`, `DSN-COMMAND-UNDO.md`, registered all 8 constraints in `e2e_coverage.yaml`, and updated domain glossary/rules and user docs.
- **WP7 Independent Subagent Audit Verdict:** `DEFECTS FOUND -> RESOLVED`. Read-only `research` subagent verified all 8 constraints across `pacframework` and `pacdesigner` source/specs and flagged: (1) `e2e_coverage.yaml` used top-level `covered:` mapping so the 8 constraints were missing — now registered and verified `0` uncovered for TASK-344 constraints; (2) minor stale `"Drawbox"` label/docstrings in `drawing_inspector.py`, `drawing_commands.py`, `protocols.py` — cleaned; (3) user/domain doc discrepancies in `scene-schema-reference.md`, `canvas-and-manipulation.md`, and `glossary.md` — fixed.

---

## III. QA (Validation & Quality Gate)
<!--
Executed after implementation is complete to demonstrate compliance with quality standards.
-->

### 1. Automated Verification
- [x] **Unit Tests:** All Framework, Scene Designer, Demo Game, Tools, Scripts, and Skills suites -> `poetry run python run_qa.py`
- [x] **Static Code Analysis (Linting/Formatting):** `poetry run python run_qa.py` (Ruff Format/Lint, Pyright, ASE Static Compliance, Docstring Audit)

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the framework's threshold requirements (90%+).
- [x] Independent read-only subagent audit completed against target spec/invariants/guideline

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY (112.60s elapsed)
========================================================================
  [PASS]  Ruff Format Check (Framework) (0.32s)
  [PASS]  Ruff Lint Check (Framework) (0.33s)
  [PASS]  Pyright Type Check (Framework) (53.05s)
  [PASS]  ASE Static Compliance Check (56.90s)
  [PASS]  Pytest Functional (Framework) (68.76s)
  [PASS]  Pytest E2E (Scene Designer) (23.22s)
  [PASS]  Pytest E2E (Framework) (17.85s)
  [PASS]  Pytest Tools (58.60s)
  [PASS]  Pytest Repository Scripts (15.65s)
  [PASS]  Pytest Agent Skills (56.90s)
  [PASS]  Ruff Format Check (Demo Game) (0.23s)
  [PASS]  Ruff Lint Check (Demo Game) (0.24s)
  [PASS]  Pyright Type Check (Demo Game) (7.04s)
  [PASS]  Pytest Functional (Demo Game) (15.55s)
  [PASS]  Pytest Compliance (Demo Game) (15.37s)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Retrospective & Efficiency Analysis

### 1. Quantitative Metrics
- **User Turns / Agent Steps:** 4 user turns / 141 agent steps
- **Phases (Tools & Turns):** Prep: 17 tools (2 user turns) | Impl: 377 tools (2 user turns)
- **Orientation Overhead:** Impl Orient: 37 calls (before first code edit) | Prep Orient: 17 calls
- **Total Tool Invocations:** 394
- **Top Tools:** `edit_file`: 144 (36.5%), `read_file`: 96 (24.4%), `call_mcp_tool`: 64 (16.2%), `run_command`: 58 (14.7%), `update_focus`: 15 (3.8%)
- **Code Churn:** +5236 / -4133 lines (Net: +1103, Total: 9369 across 83 files)
- **Read-to-Write Ratio:** 0.60 | **AST-to-View Ratio:** 0.67 | **Targeted Inspection Ratio:** 0.68

### 2. File Inspection Hotspots & Friction Loops
- **Inspection Hotspots:** None (all files inspected < 4 times).
- **Detected Friction Loops:** None detected.

### 3. Detected Recurrences & Lessons Evaluated
- 💡 High orientation overhead (37 exploration calls before first file edit). Consider initializing session with targeted skills or providing domain/module indexes.
- 💡 Multiple failed commands detected (13 failures). Check for platform incompatibilities, test setup dependencies, or missing pre-flight validation.
- 💡 Frequent file re-editing detected (18 files edited across separate turns). Indicates edit thrashing or iterative trial-and-error. Structure changes in a unified edit plan.

### 4. Actionable Lessons Learned for Repository
- **Pydantic Enum Serialization in YAML (`SceneIO.scene_to_dict`):** Always use `model_dump(mode="json", exclude_none=True, by_alias=True)` when dumping Pydantic models to `yaml.dump(..., Dumper=CustomYamlDumper)` so `Enum` fields (e.g. `AudioBus`) serialize as plain strings instead of raising `RepresenterError`.
- **Hitbox Parity on `MovingEntity`:** Overriding `MovingEntity.get_relative_bounding_box()` to respect `base_width`/`base_height` (scaled by `perspective_factor`) keeps clickable hitboxes aligned with rendered integer pixel dimensions and prevents oversized fallback hitboxes from overlapping neighboring hotspots.
- **Independent Subagent Audit Value (`HRN-TSK-001`):** The mandatory WP7 read-only subagent audit caught the `e2e_coverage.yaml` `covered:` schema mismatch and stale user/domain doc rows before the final QA gate.


## V. Post-Implementation & Archiving
<!--
Steps to execute when closing the task.
-->
- [ ] Zip the conversation log folder (from the Agent's workspace/appData session) to `TASK-344-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.

