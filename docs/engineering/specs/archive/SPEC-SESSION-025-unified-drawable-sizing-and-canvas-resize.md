---
id: SPEC-SESSION-025
title: "Unified Drawable Positioning, Integer Pixel Sizing & Interactive Canvas Resize"
type: general
status: completed
created: 2027-01-02
conversation_id: 98a6f081-3fe4-4691-9ec4-5678d44c2d0d
target_specs:
  - SPEC-FW-SCENE-RENDERING
  - SPEC-DSN-CANVAS
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-COMMAND-UNDO
---

# SPEC-SESSION-025: Unified Drawable Positioning, Integer Pixel Sizing & Interactive Canvas Resize

## 1. Session Goal
Unify positioning and sizing across all three scene drawable types (`static_img_object`, `moving_image`, and `animated_sprite`) under a single bottom-center ground-anchor + integer virtual-pixel `(width, height)` model (supporting independent X/Y scaling without 2-decimal rounding loss), and introduce interactive canvas resize handles on `EditorPane` for all drawables.

## 2. Baseline Context (Current Limitations)
- **Split Sizing Models (`SPEC-FW-SCENE-RENDERING`):**
  - `StaticImageDrawingModel` couples position and size inside `drawbox: PixelBoundingBox` (`bottom_left` / `top_right`), using a separate `calculate_drawbox_rect` layout path.
  - `MovingImageDrawingModel` exposes both `width`/`height` **and** uniform `scale: float` (ambiguous overlap).
  - `AnimatedSpriteDrawingModel` exposes only a single uniform `scale: float`, preventing independent X/Y scaling and forcing coarse 2-decimal steps in the Inspector.
- **No Interactive Canvas Resize for Moving/Animated Drawables (`SPEC-DSN-CANVAS`, `F-DSN-CANVAS-011-C-001`):**
  - Direct canvas resize handles are omitted; authors must guess numeric `scale` values in the Inspector for `animated_sprite` and `moving_image` drawables.
- **Split Inspector Controls (`SPEC-DSN-INSPECTOR`, `F-DSN-INSPECTOR-004`):**
  - `DrawingVisualSection` (732 LOC) branches heavily between `drawbox` spinboxes (`X1/Y1/X2/Y2`) for `static_img_object` and a single `Scale` spinbox for `moving_image`/`animated_sprite`.

## 3. Captured Requirements & Decisions
- **Option A1 — Unified Bottom-Center Anchor + Integer `(width, height)` SSOT (`SPEC-FW-SCENE-RENDERING`):**
  - All three drawable models (`StaticImageDrawingModel`, `MovingImageDrawingModel`, `AnimatedSpriteDrawingModel`) use `width: int | None = None` and `height: int | None = None` (`> 0` when set; `None` resolves to native asset, Object-Sheet region, or Sprite-Sheet frame pixel dimensions) as the single source of truth for base size.
  - `StaticImageDrawingModel` replaces `drawbox` with `position: PixelPoint` (bottom-center ground anchor); `MovingImageDrawingModel` and `AnimatedSpriteDrawingModel` drop `scale` (position remains owned by `movement`).
  - **Bottom-Center Ground Anchor (Universal):** `position.x` is the horizontal center (`draw_x = x - draw_width / 2.0`), and `position.y` is the ground-contact baseline (`ground_y`, used for Z-sorting, obstacle footprints, and drop shadows). `anchor_offset_y` scales with `scale_y = draw_height / native_height` so feet/base stay locked to `position.y` during resizing; `elevation` lifts visuals upward without altering `ground_y`.
  - **Perspective Scaling & Non-Uniform Aspect Preservation:** `effective_w = base_w * perspective_factor`, `effective_h = base_h * perspective_factor`, preserving any non-uniform `width / height` ratio across depth.
  - **Single Canonical Layout Path:** `calculate_entity_sprite_rect` serves all drawables and `Player` (superseding `calculate_drawbox_rect`); `EntitySpriteRenderer` and `StaticImageRenderer` render with independent `(scale_x, scale_y)`.
- **Unified Inspector Transform Controls (`SPEC-DSN-INSPECTOR`):**
  - Decomposed `DrawingTransformSection` inside `DrawingVisualSection` exposes:
    - `Position X` / `Position Y` (`QSpinBox`) for `static_img_object`.
    - Exact integer virtual-pixel `Width (px)` / `Height (px)` (`QSpinBox`, `>= 1`) — changing Width expands/shrinks symmetrically left/right around the fixed anchor; changing Height expands/shrinks upward above the fixed ground baseline.
    - Synchronized convenience `Scale X` / `Scale Y` (`QDoubleSpinBox`, computed against native dimensions), `Lock Aspect Ratio` toggle (default ON when aspect matches native), and `Reset 1:1 Native` button (clears `width`/`height` to `None`).
    - Two-tier live preview (`P-CDE-QT6-013`) committing atomic `UpdateDrawingSizeCommand` / `UpdateDrawingPositionCommand`.
- **Interactive Canvas Resize Handles (`SPEC-DSN-CANVAS`):**
  - Selecting any drawable parent node in the hierarchy tree renders 5 zoom-invariant resize handles (`NW`, `N`, `NE`, `W`, `E`) along the top and side edges of its visual bounding box on `EditorPane` alongside the bottom-center ground anchor crosshair (avoiding hit-test collision with the ground anchor on the bottom baseline, superseding `F-DSN-CANVAS-011-C-001`).
  - Dragging any resize handle keeps the bottom-center ground anchor fixed, previews live on `GamePane` (`NW`/`NE` corner drags preserve aspect ratio by default; `N`/`W`/`E` edge drags adjust height or width independently; perspective-scaled drawables divide visual delta by `perspective_factor(ground_y)` and snap via `round()` per `DR-007` to exact integer base `width`/`height`), and commits a single atomic `UpdateDrawingSizeCommand` on release.
- **Reversible Commands (`SPEC-DSN-COMMAND-UNDO`):**
  - `UpdateDrawingSizeCommand` and `UpdateDrawingPositionCommand` supersede `UpdateDrawingDrawboxCommand` and `UpdateDrawingScaleCommand`.
- **Scene YAML Migration Scope:**
  - All `scene.yaml` files in `demo_game/assets/scenes/` (5 scenes) and sibling repository `../pac-demo-project/assets/scenes/` (7 scenes + 1 reference scene) must be migrated from `drawbox` / `scale` to `position` + `width` / `height` (with a deterministic migration script verifying exact visual parity).

## 4. Architecture & Documentation Impact Checklist (For Follow-Up Implementation Task)
- `src/pacframework/core/scene/drawings.py`, `entities.py`, `scene_manager.py` — remove `drawbox` from `DrawingBaseModel`, support `(width, height)` / `(scale_x, scale_y)` on `MovingEntity`, update `SceneManager` hit-testing & obstacle pivot.
- `src/pacframework/rendering/layout.py`, `entity_sprite_renderer.py`, `static_image_renderer.py`, `drawables/{static_image,moving_image,animated_sprite}.py` — unified bottom-center layout, independent `(scale_x, scale_y)` rendering, `position` + `width`/`height` models.
- `src/pacdesigner/commands/drawing_visual_commands.py`, `drawing_commands.py`, `__init__.py` — replace `UpdateDrawingDrawboxCommand` / `UpdateDrawingScaleCommand` with `UpdateDrawingSizeCommand` / `UpdateDrawingPositionCommand`.
- `src/pacdesigner/canvaspane/drawing/{static_drawing,animated_drawing}.py`, `elements/drawable_element.py`, `registries/drawing_strategies.py`, `protocols.py`, `cutscene_overlay.py` — unified bottom-center projection + 8 interactive resize handles on `EditorPane`.
- `src/pacdesigner/inspector/drawing_visual_section.py` + new `drawing_transform_widget.py`, `drawing_inspector.py`, `hierarchy/add_drawing_dialog.py`, `state/{document_context,drawing_mutator,scene_io}.py` — decomposed transform UI + clean YAML serialization omitting `None` `width`/`height`.
- `demo_game/assets/scenes/**/scene.yaml` & `../pac-demo-project/assets/scenes/**/scene.yaml` — migrate all `static_img_object`, `moving_image`, and `animated_sprite` entries.
- `docs/user/framework/content-author/scenes-and-rendering.md` & `docs/user/designer/{property-inspectors.md,canvas-and-manipulation.md}` — update user documentation.

## 5. Progress Log
- **2027-01-02:** Initialized `SPEC-SESSION-025` on branch `docs/spec-session-025-unified-drawable-sizing-and-canvas-resize`.
- **2027-01-02:** Locked Option A1 (bottom-center anchor + integer `(width, height)` SSOT, synced `Scale X/Y`, interactive 8-handle canvas resize) with user.
- **2027-01-02:** Added `DEFINED` constraints to `FW-SCENE-RENDERING.md`, `DSN-CANVAS.md`, `DSN-INSPECTOR.md`, and `DSN-COMMAND-UNDO.md`, synced SHA-256 hashes, and verified via `pytest -m spec_compliance`.
- **2027-01-02:** Completed `/review-spec`: refined interactive resize to 5 top/side handles (`NW`, `N`, `NE`, `W`, `E`) to avoid collision with the bottom-center ground anchor crosshair, clarified multiplicative `Perspective Scaling` semantics and WP5 migration parity rule (omit `width`/`height` for perspective-scaled entities so legacy ignored `scale` is not double-scaled), added `DR-007` strict-int and `round()` references, and re-synced hashes with 0 compliance errors.
- **Next:** Await user confirmation to run `/finalize-spec-session SPEC-SESSION-025` (strict user-invocation rule) and proceed to implementation task `TASK-344`.
