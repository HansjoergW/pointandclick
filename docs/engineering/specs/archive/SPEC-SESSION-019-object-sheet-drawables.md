---
id: SPEC-SESSION-019
title: "Object Sheet Manifests & Sub-Region Static Drawables"
type: general
status: completed
created: 2026-12-22
conversation_id: 18f688f4-069f-4eb2-960e-635e21069348
target_specs:
  - SPEC-FW-SCENE-RENDERING
  - SPEC-FW-CLI
  - SPEC-DSN-CANVAS
  - SPEC-DSN-HIERARCHY
  - SPEC-DSN-INSPECTOR
  - SPEC-DSN-SHELL
---

# SPEC-SESSION-019: Object Sheet Manifests & Sub-Region Static Drawables

## 1. Session Goal
Specify end-to-end support for **Object Sheets** across `pacframework` and `pacdesigner`:
1. **Object-Sheet Manifest (YAML):** Declarative YAML manifest (parallel to `SpriteManifestModel`) pairing an `Object Sheet` image (e.g., `demo_game/assets/objects/wild_west_shop_objectsheet.png`) with named rectangular object regions.
2. **Sub-Region Static & Moving Drawables:** Allow `StaticImageDrawingModel` (`static_img_object`) and `MovingImageDrawingModel` (`moving_image`) to reference either a standalone image file or a single named object from an `Object-Sheet Manifest`, with 1:1 visual parity between `pacframework` (Arcade) and `pacdesigner` (`GamePane` / `StaticDrawing`).
3. **Expanded Visual Picker in Scene Designer:** Expand `Object-Sheet Manifest` files directly inside `ScopedAssetPicker` (default scope `assets/objects/`) so authors see all selectable objects (standalone images + individual sheet objects) as visual tiles in one unified picker, hiding raw backing sheet images.
4. **Object Sheet Slicer (`DRAFT`):** Capture a `DRAFT` specification in `DSN-SHELL` for a future visual Object Sheet Slicer tool in `pacdesigner`.

## 2. Baseline Context (Framework & Designer Capabilities)
- **Sprite Manifest Convention (`src/pacframework/rendering/animation/models.py`):**
  - `SpriteManifestModel` uses `sprite_id: str`, `image: str` (relative path to sheet image), `frame_size: FrameSizeModel(width, height)`, and `animations: dict[str, AnimationConfigModel]`.
- **Static & Moving Image Drawables (`src/pacframework/rendering/drawables/`):**
  - `StaticImageDrawingModel` (`type: "static_img_object"`) and `MovingImageDrawingModel` (`type: "moving_image"`) both define `image: str` and load a full `arcade.Texture` via `arcade.load_texture(...)`.
- **Designer Projection & Selection (`src/pacdesigner/`):**
  - `StaticDrawing` (`canvaspane/drawing/static_drawing.py`) loads and caches the full `QPixmap(str(self._image_path))`.
  - `ScopedAssetPicker` (`dialogs/scoped_asset_picker.py`) browses image files in a scoped project subfolder.
  - `AddDrawingDialog` (`hierarchy/add_drawing_dialog.py`) and `DrawingInspector` (`inspector/drawing_inspector.py`) use `ScopedAssetPicker` for static image assets.

## 3. Captured Requirements & Decisions
- **Domain Terminology (`docs/domain/glossary.md`):** Added canonical terms `Object Sheet` and `Object-Sheet Manifest`.
- **Manifest Schema (`ObjectSheetManifestModel`):** Follows `SpriteManifestModel` conventions:
  - `sheet_id: str`, `image: str` (resolved relative to manifest directory with fallback to `assets_path`), `objects: dict[str, ObjectRegionModel]` where `ObjectRegionModel` defines top-left pixel coordinates `x: int >= 0`, `y: int >= 0`, `width: int > 0`, `height: int > 0`.
  - Registered in `SCHEMA_REGISTRY` as `object_sheet` for `pac schema export` (`F-FW-CLI-002-C-004`).
- **Drawing Model Integration (Option 2A + 2b):**
  - Reuse `image: str` + optional `object_id: str | None = None` on both `StaticImageDrawingModel` and `MovingImageDrawingModel`.
  - Model validator enforces: `.yaml`/`.yml` manifest path requires non-empty `object_id`; binary image path forbids `object_id`.
  - Both runtime drawables delegate to a shared static-image/object-sheet texture loader with `(manifest_path, object_id)` texture caching and explicit `EngineError` validation (`InvalidAssetManifestError` / `AssetNotFoundError`).
- **Designer Canvas & Inspector Parity:**
  - `StaticDrawing` crops the backing `QPixmap` to `(x, y, width, height)` via `QPixmap.copy(...)` and caches the result (`F-DSN-CANVAS-008-C-014`).
  - `DrawingInspector` displays both `image` and `object_id`, computes aspect ratio from cropped object dimensions, and commits `(image, object_id)` atomically via a single `QUndoCommand` (`F-DSN-INSPECTOR-004-C-009`).
- **Expanded `ScopedAssetPicker` (Options 3a + 3b):**
  - Default scope for `static_img_object` and `moving_image` is `assets/objects/` (`F-DSN-HIERARCHY-005-C-003`, `F-DSN-INSPECTOR-007-C-008`).
  - Inline expansion of valid `Object-Sheet Manifest` `.yaml`/`.yml` files into individual cropped-thumbnail tiles searchable by `object_id` and `sheet_id`.
  - Backing sheet images referenced by a manifest in the scanned directory are hidden from standalone tiles; picker returns typed `(asset_path, object_id | None)` (`F-DSN-INSPECTOR-007-C-009`).
- **Object Sheet Slicer (`DRAFT`):**
  - Added `F-DSN-SHELL-004` (`DRAFT`, `Tested: false`) for a future `Tools -> Object Sheet Slicer...` dialog.

## 4. Architecture & Documentation Impact Checklist (For Implementation Task)
When planning and implementing the follow-up task(s), verify and update the following architecture and user documentation artifacts:
- `docs/product/architecture/asset_directory.md` — document `assets/objects/` convention and `Object-Sheet Manifest` (`*.yaml`) + `Object Sheet` (`*.png`) pairing.
- `docs/product/architecture/subsystems/drawables_and_rendering.md` — document `ObjectSheetManifestModel`, `ObjectRegionModel`, and shared static-image/sub-region texture loader.
- `docs/product/architecture/subsystems/scene_designer_canvas.md` — document `StaticDrawing` sub-region `QPixmap.copy(...)` parity.
- `docs/product/specs/fw/surface_ownership.yaml` — register new public symbols (`ObjectSheetManifestModel`, `ObjectRegionModel`, loader) under `FW-SCENE-RENDERING` so anti-drift compliance (`P-DOC-SPC-009`) stays green.
- `docs/user/framework/` & `docs/user/designer/` — document Object Sheet authoring, `object_id` scene YAML usage, and expanded `ScopedAssetPicker` workflow.
- `demo_game/assets/objects/wild_west_shop_objectsheet.yaml` — author companion manifest for the reference `wild_west_shop_objectsheet.png` asset if included in demo validation.

## 5. Progress Log
- **2026-12-22:** Initialized `SPEC-SESSION-019` on branch `docs/spec-session-019-object-sheet-drawables` in `docs/engineering/specs/active/`.
- **2026-12-22:** Aligned all design decisions with user (`1`, `2A`, `2b`, `3a`, `3b`, `4`).
- **2026-12-22:** Updated [glossary.md](../../../domain/glossary.md) (`Object Sheet`, `Object-Sheet Manifest`) and authored `DEFINED` constraints in [FW-SCENE-RENDERING.md](../../../product/specs/fw/FW-SCENE-RENDERING.md) (`F-FW-SCENE-RENDERING-004-C-004`, `F-FW-SCENE-RENDERING-007`), [FW-CLI.md](../../../product/specs/fw/FW-CLI.md) (`F-FW-CLI-002-C-004`), [DSN-CANVAS.md](../../../product/specs/dsn/DSN-CANVAS.md) (`F-DSN-CANVAS-008-C-014`), [DSN-HIERARCHY.md](../../../product/specs/dsn/DSN-HIERARCHY.md) (`F-DSN-HIERARCHY-005-C-003`), [DSN-INSPECTOR.md](../../../product/specs/dsn/DSN-INSPECTOR.md) (`F-DSN-INSPECTOR-004-C-009`, `F-DSN-INSPECTOR-007-C-008..009`), plus `DRAFT` feature `F-DSN-SHELL-004` in [DSN-SHELL.md](../../../product/specs/dsn/DSN-SHELL.md) with synchronized hashes.
- **2026-12-22:** Completed `/review-spec`: tightened `MovingImageDrawable` `assets_path` resolution parity (`F-FW-SCENE-RENDERING-004-C-004`), `DR-007` integer / non-empty manifest field constraints (`F-FW-SCENE-RENDERING-007-C-001`), `AddDrawingDialog` scope accuracy (`F-DSN-HIERARCHY-005-C-003`), atomic `(image, object_id)` transition & clearing (`F-DSN-INSPECTOR-004-C-009`), and `ScopedAssetPicker` malformed-YAML resilience + pre-selection (`F-DSN-INSPECTOR-007-C-008..009`).
- **Next:** Finalize and archive via `/finalize-spec-session SPEC-SESSION-019`, then create the implementation task.
